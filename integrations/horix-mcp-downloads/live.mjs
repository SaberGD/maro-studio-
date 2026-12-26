// Drives a real editor through an installed package: node live.mjs <mcp.json> [design]
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { setTimeout as delay } from "node:timers/promises";
const [file, mode] = process.argv.slice(2);
const { command, args, env } = Object.values(JSON.parse(readFileSync(file, "utf8")).mcpServers)[0];
const server = spawn(command, args, { env: { ...process.env, ...env }, stdio: ["pipe", "pipe", "inherit"] });
const lines = createInterface({ input: server.stdout })[Symbol.asyncIterator]();
let id = 0;
async function rpc(method, params = {}) {
  server.stdin.write(JSON.stringify({ jsonrpc: "2.0", id: ++id, method, params }) + "\n");
  return JSON.parse((await lines.next()).value).result;
}
async function call(name, args = {}) {
  const r = await rpc("tools/call", { name: "horix_" + name, arguments: args });
  console.log(name, r.isError ? "ERROR" : "ok", r.content[0].text.slice(0, 300));
  return r;
}
// The editor may still be starting.
async function ready(name, args) {
  for (let i = 0; ; i++) {
    const r = await call(name, args);
    if (!r.isError || i === 30) return r;
    await delay(3000);
  }
}
await rpc("initialize");
if (mode === "design") {
  const r = await call("design", {
    width: 540, height: 675,
    layers: [
      { kind: "rect", name: "BG", x: 0, y: 0, w: 540, h: 675, color: "#310f25", endColor: "#0c0b15" },
      { kind: "ellipse", name: "Dot", x: 170, y: 120, w: 200, h: 200, color: "#ffc46d" },
      { kind: "text", name: "Title", x: 20, y: 380, w: 500, h: 120, color: "#fff3df", text: "صمّم فكرتك", size: 80, bold: true },
    ],
  });
  assert(!r.isError);
}
const before = JSON.parse((await ready("get_document")).content[0].text);
if (mode === "design") assert.equal(before.layers.length, 3);
assert(!(await call("create_layer", { name: "تجربة" })).isError);
const after = JSON.parse((await call("get_document")).content[0].text);
assert.equal(after.layers.length, before.layers.length + 1);
assert(!(await call("undo")).isError);
assert(!(await call("redo")).isError);
server.kill();
console.log("live: ok");
