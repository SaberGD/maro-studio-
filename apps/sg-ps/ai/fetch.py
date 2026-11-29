#!/usr/bin/env python3
"""Download (once, cached) and verify the files HORIX AI selection ships with.

Usage: python3 -I apps/sg-ps/ai/fetch.py <dest dir> models|web|windows|macos|linux

  models   the desktop apps' models: MobileSAM image encoder + mask decoder (Quick / Object
           Selection) and IS-Net general use (Select Subject, 179 MB)
  web      the web build's models: MobileSAM, and IS-Net for Select Subject converted to half
           precision (89 MB, same accuracy: IoU 0.930 on 80 DUTS-TE photos; needs the onnx and
           onnxruntime Python packages)
  windows  onnxruntime.dll with DirectML (graphics cards; Microsoft onnxruntime 1.22.0, MIT) and
           DirectML.dll (Microsoft DirectML 1.15.4, redistributable)
  macos    libonnxruntime.dylib (universal2)
  linux    libonnxruntime.so

IS-Net ships with its MaxPool layers rounding down (see floor_pools): onnxruntime-web's WebGPU
cannot run them rounding up, and at 1024 x 1024 every pooled size is even, so the answer is the
same to the bit.

Every download is checked against the SHA-256 below, so a changed or tampered file fails the
build. The cache is $HORIX_AI_CACHE (default .sgps-build/ai-cache in the repository).
"""

import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

SAM = "https://huggingface.co/Acly/MobileSAM/resolve/main/"
REMBG = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/"
NUGET = "https://www.nuget.org/api/v2/package/"
FILES = {
    "mobile_sam_image_encoder.onnx": (SAM + "mobile_sam_image_encoder.onnx", "580f5fb648ea1062c0aabc26217aed56921985f03f0cbbd852bba81d760cc749"),
    "sam_mask_decoder_multi.onnx": (SAM + "sam_mask_decoder_multi.onnx", "8976b90a87ba50a6a72217a5ff994f7d25ce16f2229fcc1ed259e1294c622ffe"),
    # IS-Net (xuebinqin/DIS), Apache-2.0, as exported by rembg.
    "isnet-general-use.onnx": (REMBG + "isnet-general-use.onnx", "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a"),
    # onnxruntime built with DirectML, and DirectML itself (NuGet packages).
    "Microsoft.ML.OnnxRuntime.DirectML.1.22.0.nupkg": (NUGET + "Microsoft.ML.OnnxRuntime.DirectML/1.22.0", "29f9872d786236b79aa83f94482f3a17c14297e4833768d6d0ed4883ee732e60"),
    "Microsoft.AI.DirectML.1.15.4.nupkg": (NUGET + "Microsoft.AI.DirectML/1.15.4", "4e7cb7ddce8cf837a7a75dc029209b520ca0101470fcdf275c1f49736a3615b9"),
    "Microsoft.ML.OnnxRuntime.1.22.0.nupkg": (NUGET + "Microsoft.ML.OnnxRuntime/1.22.0", "d571e63a2329baacb713f441e65ad75284de354db6e1ac435fe4bebbb417986a"),
}
ROOT = Path(__file__).resolve().parents[3]


def get(name: str) -> bytes:
    url, sha = FILES[name]
    cache = Path(os.environ.get("HORIX_AI_CACHE") or ROOT / ".sgps-build" / "ai-cache")
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    if not path.is_file():
        print(f"fetch: downloading {url}", file=sys.stderr)
        tmp = path.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=600) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f)
        tmp.replace(path)
    data = path.read_bytes()
    got = hashlib.sha256(data).hexdigest()
    if sha and got != sha:
        path.unlink()
        sys.exit(f"fetch: {name}: SHA-256 {got} does not match {sha}")
    return data


def floor_pools(model: bytes) -> bytes:
    """IS-Net with ceil_mode=0 on its 33 MaxPool layers (the attribute's bytes edited in place)."""
    up, down = b"\x0a\x09ceil_mode\x18\x01", b"\x0a\x09ceil_mode\x18\x00"
    if model.count(up) != 33:
        sys.exit(f"fetch: IS-Net: expected 33 MaxPool ceil_mode=1, found {model.count(up)}")
    return model.replace(up, down)


def half(name: str) -> bytes:
    """`name` (checked by get) converted to float16 with float32 input and output, cached."""
    src = get(name)
    cache = Path(os.environ.get("HORIX_AI_CACHE") or ROOT / ".sgps-build" / "ai-cache")
    out = cache / (hashlib.sha256(src).hexdigest()[:16] + "-fp16.onnx")
    if not out.is_file():
        import onnx  # noqa: PLC0415 (only the web build needs these)
        from onnxruntime.transformers.float16 import convert_float_to_float16  # noqa: PLC0415

        print(f"fetch: converting {name} to float16", file=sys.stderr)
        model = convert_float_to_float16(onnx.load_from_string(src), keep_io_types=True)
        tmp = out.with_suffix(".part")
        onnx.save(model, str(tmp))
        tmp.replace(out)
    return out.read_bytes()


def member(archive: bytes, name: str) -> bytes:
    with zipfile.ZipFile(io.BytesIO(archive)) as package:
        return package.read(name)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dest, what = Path(sys.argv[1]), sys.argv[2]
    dest.mkdir(parents=True, exist_ok=True)
    if what in ("models", "web"):
        sam = ("mobile_sam_image_encoder.onnx", "sam_mask_decoder_multi.onnx")
        for n in sam:
            (dest / n).write_bytes(get(n))
        if what == "models":
            (dest / "isnet-general-use.onnx").write_bytes(floor_pools(get("isnet-general-use.onnx")))
        else:
            (dest / "isnet_fp16.onnx").write_bytes(floor_pools(half("isnet-general-use.onnx")))
    elif what == "windows":
        ort = get("Microsoft.ML.OnnxRuntime.DirectML.1.22.0.nupkg")
        (dest / "onnxruntime.dll").write_bytes(member(ort, "runtimes/win-x64/native/onnxruntime.dll"))
        (dest / "LICENSE-onnxruntime.txt").write_bytes(member(ort, "LICENSE"))
        plain = get("Microsoft.ML.OnnxRuntime.1.22.0.nupkg")
        (dest / "ThirdPartyNotices-onnxruntime.txt").write_bytes(member(plain, "ThirdPartyNotices.txt"))
        dml = get("Microsoft.AI.DirectML.1.15.4.nupkg")
        (dest / "DirectML.dll").write_bytes(member(dml, "bin/x64-win/DirectML.dll"))
        (dest / "LICENSE-DirectML.txt").write_bytes(member(dml, "LICENSE.txt") + b"\n\n" + member(dml, "ThirdPartyNotices.txt"))
    elif what in ("macos", "linux"):
        ort = get("Microsoft.ML.OnnxRuntime.1.22.0.nupkg")
        if what == "macos":
            with tempfile.TemporaryDirectory() as directory:
                slices = []
                for arch in ("arm64", "x64"):
                    path = Path(directory) / f"onnxruntime-{arch}.dylib"
                    path.write_bytes(member(ort, f"runtimes/osx-{arch}/native/libonnxruntime.dylib"))
                    slices.append(path)
                subprocess.run(["lipo", "-create", *slices, "-output", dest / "libonnxruntime.dylib"], check=True)
        else:
            (dest / "libonnxruntime.so").write_bytes(member(ort, "runtimes/linux-x64/native/libonnxruntime.so"))
        (dest / "LICENSE-onnxruntime.txt").write_bytes(member(ort, "LICENSE"))
        (dest / "ThirdPartyNotices-onnxruntime.txt").write_bytes(member(ort, "ThirdPartyNotices.txt"))
    else:
        sys.exit(__doc__)
    print(f"fetch: {what} -> {dest}", file=sys.stderr)


if __name__ == "__main__":
    main()
