import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:net";
import { createInterface } from "node:readline";
import { createHmac } from "node:crypto";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

test("stdio to simulated authenticated live window", async (t) => {
  const dir = mkdtempSync(join(tmpdir(), "horix-"));
  const tokenFile = join(dir, "agent-control.token");
  const token = "a".repeat(64);
  let trusted = true,
    calls = 0;
  const tcp = createServer((socket) => {
    let proof;
    createInterface({ input: socket }).on("line", (line) => {
      const { id, method, params } = JSON.parse(line);
      let result;
      if (method === "auth.challenge") {
        const serverNonce = "b".repeat(64);
        proof = (role) =>
          createHmac("sha256", token)
            .update(
              "photocraft-control-v1 " +
                role +
                "\n" +
                params.clientNonce +
                "\n" +
                serverNonce,
            )
            .digest("hex");
        result = {
          serverNonce,
          serverProof: trusted ? proof("server") : token,
        };
      } else if (method === "auth") {
        assert(trusted);
        assert.equal(params.proof, proof("client"));
        result = { authenticated: true };
      } else {
        calls++;
        if (method === "ui.screenshot") result = { base64: "iVBORw0KGgo=" };
        else {
          assert.equal(method, "engine.execute");
          result = params;
        }
      }
      socket.write(JSON.stringify({ id, ok: true, result }) + "\n");
    });
  });
  await new Promise((r) => tcp.listen(0, "127.0.0.1", r));
  const client = new Client({ name: "test", version: "1" });
  t.after(async () => {
    await client.close();
    tcp.close();
    rmSync(dir, { recursive: true });
  });
  await client.connect(
    new StdioClientTransport({
      command: process.execPath,
      args: ["horix.cjs"],
      env: { HORIX_SETTINGS: dir, HORIX_PREVIEW: "1" },
    }),
  );
  const call = (name, args = {}) =>
    client.callTool({ name: "horix_" + name, arguments: args });
  assert.equal((await client.listTools()).tools.length, 16);
  assert((await call("get_document")).isError);
  writeFileSync(tokenFile, token);
  writeFileSync(
    join(dir, "agent-connection.json"),
    JSON.stringify({ version: 1, port: tcp.address().port, tokenFile }),
  );
  assert((await call("create_layer", { name: "" })).isError);
  for (const [tool, command] of Object.entries({
    get_document: "document.inspect",
    create_layer: "layer.new.layer",
    undo: "edit.undo",
    redo: "edit.redo",
  })) {
    const params = tool === "create_layer" ? { name: "تجربة" } : {};
    const response = await call(tool, params);
    assert.deepEqual(JSON.parse(response.content[0].text), { command, params });
  }
  assert.equal((await call("get_preview")).content[0].type, "image");
  trusted = false;
  assert((await call("undo")).isError);
  assert.equal(calls, 5);
});

test("restrict tools to configured editors, keep previews off and validate arguments", async (t) => {
  const client = new Client({ name: "safety-test", version: "1" });
  t.after(() => client.close());
  await client.connect(
    new StdioClientTransport({
      command: process.execPath,
      args: ["horix.cjs"],
      env: { HORIX_VECTORS: "/missing/editor" },
    }),
  );
  const { tools } = await client.listTools();
  assert(tools.some((x) => x.name === "horix_vectors_path"));
  assert(
    !tools.some(
      (x) =>
        x.name.includes("preview") ||
        x.name === "horix_invert" ||
        x.name.startsWith("horix_cut"),
    ),
  );
  for (const [name, args] of [
    ["connect", { app: "cut" }],
    ["vectors_path", { d: "<script>" }],
    ["vectors_rectangle", { width: -4, height: 10, x: 0, y: 0 }],
    ["vectors_move", { dx: 12, dy: 8 }],
  ]) {
    const r = await client.callTool({ name: "horix_" + name, arguments: args });
    assert(r.isError);
  }
});

test("Windows listener must match protocol, local port, remote wildcard and editor PID", async () => {
  const { matchesWindowsListener } = await import("./desktop.mjs");
  const row = "  TCP    127.0.0.1:4567   0.0.0.0:0    LISTENING     1234\r\n";
  assert(matchesWindowsListener(row, 4567, 1234));
  assert(!matchesWindowsListener(row, 456, 1234));
  assert(!matchesWindowsListener(row, 4567, 123));
  for (const fake of [row.replace("TCP", "UDP"), row.replace("127.0.0.1", "0.0.0.0"),
    row.replace("0.0.0.0:0", "127.0.0.1:3456")])
    assert(!matchesWindowsListener(fake, 4567, 1234));
});
