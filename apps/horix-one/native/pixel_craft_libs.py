"""Pixel's craft-libs crates from a local copy: python3 -I pixel_craft_libs.py <pixel source> <craft-libs copy>

One build holds one hayro, and it is the one of Horix Vectors' and Horix Layout's (newer) craft-libs.
PhotoCraft's own craft-libs revision needs a small change to build with it (patches/craft-libs), which
a git dependency cannot carry. So the crates PhotoCraft takes from its revision become path
dependencies on a copy of that same revision; `[patch.crates-io]` (the shared set) stays as it is.
`--rev` prints the revision instead.
"""
import os
import re
import sys
import tomllib
from pathlib import Path

DEP = re.compile(r'^(?P<key>[\w-]+) = \{(?P<body>[^\n]*git = "https://github\.com/storytold/craft-libs"[^\n]*)\}', re.M)


def revision(pixel: Path) -> str:
    deps = tomllib.loads((pixel / "Cargo.toml").read_text(encoding="utf-8"))["workspace"]["dependencies"]
    return deps["craft"]["rev"]


def main() -> None:
    if sys.argv[1] == "--rev":
        print(revision(Path(sys.argv[2])))
        return
    pixel, libs = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    rev = revision(pixel)
    where = {}
    for m in sorted(libs.glob("crates/*/Cargo.toml")):
        where[tomllib.loads(m.read_text(encoding="utf-8"))["package"]["name"]] = m.parent
    n = 0
    for manifest in [pixel / "Cargo.toml", *sorted(pixel.glob("crates/*/Cargo.toml")), *sorted(pixel.glob("apps/*/Cargo.toml"))]:
        text = manifest.read_bytes().decode("utf-8").replace("\r\n", "\n")
        head, mark, tail = text.partition("[patch.crates-io]")

        def local(m: re.Match) -> str:
            nonlocal n
            if f'rev = "{rev}"' not in m["body"]:
                return m[0]
            name = re.search(r'package = "([^"]+)"', m["body"])
            crate = where.get(name[1] if name else m["key"])
            if crate is None:
                sys.exit(f"pixel_craft_libs: {m['key']} is not in craft-libs {rev[:8]}")
            path = Path(os.path.relpath(crate, manifest.parent)).as_posix()
            body = re.sub(r'git = "[^"]+"', f'path = "{path}"', m["body"])
            body = re.sub(r', *rev = "[^"]+"', "", body)
            n += 1
            return f'{m["key"]} = {{{body}}}'

        new = DEP.sub(local, head)
        if rev in new:
            sys.exit(f"pixel_craft_libs: {manifest} still takes craft-libs {rev[:8]} from git")
        if new != head:
            manifest.write_bytes((new + mark + tail).encode("utf-8"))
    print(f"HORIX One: {n} craft-libs dependencies of Pixel from {libs.name} ({rev[:8]})")


main()
