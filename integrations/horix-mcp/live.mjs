import assert from "node:assert/strict";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
const client = new Client({ name: "desktop-smoke", version: "1" });
const env = Object.fromEntries(
  Object.entries(process.env).filter(
    ([key]) =>
      key.startsWith("HORIX_") ||
      [
        "PHOTOCRAFT_CPU_CANVAS",
        "WGPU_BACKEND",
        "LP_NUM_THREADS",
        "XDG_RUNTIME_DIR",
        "DISPLAY",
        "XAUTHORITY",
        "HOME",
        "PATH",
      ].includes(key),
  ),
);
await client.connect(
  new StdioClientTransport({
    command: process.execPath,
    args: ["horix.cjs"],
    env,
  }),
);
if (!Object.keys(env).some((k) => /^HORIX_(PHOTO|VECTORS|MOTION|CUT)$/.test(k)))
  throw Error("Select at least one isolated test editor");
let errors = 0;
async function call(name, args = {}) {
  const r = await client.callTool({ name: "horix_" + name, arguments: args });
  if (r.isError) errors++;
  const t = r.content[0].text || "{}";
  console.log(name, r.isError ? "ERROR" : "OK", t.slice(0, 120));
  if (!r.isError) return JSON.parse(t);
}
const box = { width: 800, height: 600 },
  title = { text: "Saber", size: 48 },
  point = { x: 25, y: 70 };
for (const app of ["photo", "vectors", "motion", "cut"]) {
  if (!env["HORIX_" + app.toUpperCase()]) continue;
  if (!(await call("connect", { app }))) continue;
  if (app === "photo") {
    await call("new", box);
    await call("brightness", { brightness: 20, contrast: 10 });
    await call("blur", { radius: 1 });
    await call("invert");
    await call("resize", { width: 640, height: 480 });
    const added = await call("create_layer", { name: "Design" });
    await call("duplicate");
    await call("select_layer", { layer: added?.layer });
    await call("layer", { opacity: 0.75 });
    await call("text", { ...point, ...title });
    await call("edit_text", { text: "HORIX" });
    await call("get_document");
  }
  if (app === "vectors") {
    await call("vectors_new", box);
    const rect = await call("vectors_rectangle", {
      ...point,
      width: 200,
      height: 180,
    });
    await call("vectors_fill", { color: "#ea993f" });
    await call("vectors_move", { dx: 50, dy: 10 });
    const ellipse = await call("vectors_ellipse", {
      ...point,
      width: 90,
      height: 90,
    });
    await call("vectors_select", { ids: [rect?.id, ellipse?.id] });
    await call("vectors_group");
    await call("vectors_rotate", { angle: 25 });
    await call("vectors_scale", { sx: 90, sy: 90 });
    await call("vectors_path", { d: "M10 10 L80 10 L45 80 Z" });
    const label = await call("vectors_text", { ...point, ...title });
    if (label?.id)
      await call("vectors_edit_text", { id: label.id, text: "HORIX" });
    await call("vectors_get_document");
  }
  if (app === "motion") {
    await call("motion_new", { ...box, duration: 10, name: "Intro" });
    const layer = await call("motion_text", title);
    await call("motion_time", { time: 1 });
    if (layer?.layer)
      await call("motion_opacity_key", {
        layer: layer.layer,
        time: 1,
        value: 55,
      });
    await call("motion_inspect");
  }
  if (app === "cut") {
    // The control port starts before the project is ready. Retry reads only.
    for (let i = 0; i < 30; i++) {
      const state = await client.callTool({ name: "horix_cut_inspect", arguments: {} });
      if (!state.isError) break;
      if (i === 29 || !state.content[0].text.includes("still starting"))
        throw Error(state.content[0].text);
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    await call("cut_marker", { name: "Edit", seconds: 1 });
    await call("cut_split", { seconds: 2 });
    const seq = await call("cut_inspect");
    const ticks = 254016000000;
    assert(seq.markers.some((m) => m.name === "Edit" && m.start === ticks));
    assert(
      [...seq.audio, ...seq.video].some((t) =>
        t.items.some((c) => c.end === 2 * ticks),
      ),
    );
  }
  const prefix = app === "photo" ? "" : app + "_";
  await call(prefix + "undo");
  await call(prefix + "redo");
  if (env.HORIX_PREVIEW === "1") await call(prefix + "get_preview");
}
await client.close();
process.exitCode = errors ? 1 : 0;
