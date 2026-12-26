import { PNG } from "pngjs";
import jpeg from "jpeg-js";
// Keep large screenshots below client transport limits.
export function preview(data) {
  if (!data?.startsWith("iVBOR")) throw Error("No PNG returned");
  if (data.length < 1200000)
    return { type: "image", data, mimeType: "image/png" };
  const bytes = Buffer.from(data, "base64");
  if (bytes.readUInt32BE(16) * bytes.readUInt32BE(20) > 34000000)
    throw Error("Reduce the editor window size");
  const image = PNG.sync.read(bytes);
  const scale = Math.min(1, 1440 / Math.max(image.width, image.height));
  const width = Math.max(1, Math.floor(scale * image.width)),
    height = Math.max(1, Math.floor(scale * image.height));
  const pixels = Buffer.alloc(width * height * 4);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < width; x++) {
      const offset =
        4 * (Math.floor(y / scale) * image.width + Math.floor(x / scale));
      pixels.writeUInt32LE(
        image.data.readUInt32LE(offset),
        (y * width + x) * 4,
      );
    }
  return {
    type: "image",
    data: jpeg
      .encode({ width, height, data: pixels }, 82)
      .data.toString("base64"),
    mimeType: "image/jpeg",
  };
}
