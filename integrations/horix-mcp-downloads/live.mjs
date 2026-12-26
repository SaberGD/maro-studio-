// Drives a real editor through an installed package: node live.mjs <mcp.json> [design]
import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import { createHmac } from "node:crypto";
import { readFileSync } from "node:fs";
import { connect } from "node:net";
import { join } from "node:path";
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
// A machine without a graphics card gets a dialog that says so, and agents wait until it is closed.
// The packages leave that to the person at the window; here it is closed over the same connection.
async function closeDialog() {
  let port, tokenFile;
  if (mode === "design") {
    const line = execFileSync("ps", ["-axww", "-o", "args="], { encoding: "utf8" });
    [, port, tokenFile] = line.match(/--control (\d+) --control-token-file (.+?agent-control\.token)/);
  } else ({ port, tokenFile } = JSON.parse(readFileSync(join(env.HORIX_SETTINGS, "agent-connection.json"), "utf8")));
  const socket = connect(Number(port), "127.0.0.1");
  const replies = createInterface({ input: socket })[Symbol.asyncIterator]();
  const ask = async (id, method, params) => {
    socket.write(JSON.stringify({ id, method, params }) + "\n");
    return JSON.parse((await replies.next()).value);
  };
  const clientNonce = "c".repeat(64);
  const { serverNonce } = (await ask(1, "auth.challenge", { clientNonce })).result;
  const proof = createHmac("sha256", readFileSync(tokenFile, "utf8").trim())
    .update(["photocraft-control-v1 client", clientNonce, serverNonce].join("\n")).digest("hex");
  await ask(2, "auth", { proof });
  const { dialogs } = (await ask(3, "ui.inspect", {})).result;
  for (const dialog of dialogs) {
    const reply = await ask(4, "ui.dialog.cancel", { dialog: dialog.id });
    console.log("closed dialog", dialog.title ?? dialog.id, reply.ok ? "" : reply.error);
  }
  socket.destroy();
}
// The editor may still be starting.
async function ready(name, args) {
  for (let i = 0; ; i++) {
    const r = await call(name, args);
    if (!r.isError || i === 30) return r;
    if (r.content[0].text.includes("modal dialog")) await closeDialog();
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
