import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { createConnection } from "node:net";
import { readFileSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { homedir } from "node:os";
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

const env = process.env;
const settings =
  env.HORIX_SETTINGS ||
  (process.platform === "darwin"
    ? join(homedir(), "Library/Application Support/HORIX")
    : join(env.APPDATA || join(homedir(), ".config"), "HORIX"));
if (process.argv.includes("--config")) {
  const dir = resolve(process.argv[3] || settings);
  console.log(
    JSON.stringify(
      {
        mcpServers: {
          horix: {
            command: process.execPath,
            args: [resolve(process.argv[1])],
            env: { HORIX_SETTINGS: dir },
          },
        },
      },
      null,
      2,
    ),
  );
  process.exit(0);
}

async function request(method, params) {
  const file = join(settings, "agent-connection.json");
  if (!existsSync(file))
    throw Error(
      "Open HORIX, enable Allow Agent Control and set Control Port. Check HORIX_SETTINGS.",
    );
  const { version, port, tokenFile } = JSON.parse(readFileSync(file, "utf8"));
  if (
    version !== 1 ||
    !Number.isInteger(port) ||
    port < 1 ||
    port > 65535 ||
    resolve(tokenFile) !== resolve(settings, "agent-control.token")
  )
    throw Error("Invalid HORIX connection metadata");
  const token = readFileSync(tokenFile, "utf8").trim();
  const hex = /^[a-f0-9]{64}$/;
  if (!hex.test(token)) throw Error("Invalid HORIX credential");
  const socket = createConnection(port, "127.0.0.1");
  const timer = setTimeout(
    () =>
      socket.destroy(
        Error("HORIX timeout. Check the document before retrying."),
      ),
    30000,
  );
  const stream = socket.iterator({ destroyOnReturn: false });
  async function call(id, method, params) {
    socket.write(JSON.stringify({ id, method, params }) + "\n");
    let line = "";
    while (true) {
      const { value: chunk, done } = await stream.next();
      if (done) break;
      line += chunk;
      if (line.length > 24000000) throw Error("Response too large");
      if (!line.includes("\n")) continue;
      const reply = JSON.parse(line);
      if (reply.id !== id || reply.ok !== true)
        throw Error(reply.error || "Invalid response");
      return reply.result;
    }
    throw Error("HORIX disconnected");
  }
  try {
    socket.setEncoding("utf8");
    const clientNonce = randomBytes(32).toString("hex");
    const { serverNonce, serverProof } = await call(1, "auth.challenge", {
      clientNonce,
    });
    const proof = (role) =>
      createHmac("sha256", token)
        .update(
          ["photocraft-control-v1 " + role, clientNonce, serverNonce].join(
            "\n",
          ),
        )
        .digest("hex");
    if (
      !hex.test(serverNonce) ||
      !hex.test(serverProof) ||
      !timingSafeEqual(Buffer.from(serverProof), Buffer.from(proof("server")))
    )
      throw Error("Untrusted HORIX listener");
    if (!(await call(2, "auth", { proof: proof("client") })).authenticated)
      throw Error("Authentication failed");
    return await call(3, method, params);
  } finally {
    clearTimeout(timer);
    socket.destroy();
  }
}

const server = new McpServer({ name: "horix-local", version: "0.1.0" });
function tool(
  name,
  description,
  command,
  inputSchema = {},
  readOnlyHint = false,
) {
  server.registerTool(
    "horix_" + name,
    {
      description,
      inputSchema,
      annotations: {
        readOnlyHint,
        destructiveHint: !readOnlyHint,
        openWorldHint: false,
      },
    },
    async (args) => {
      const result = await request("engine.execute", { command, params: args });
      return { content: [{ type: "text", text: JSON.stringify(result) }] };
    },
  );
}
tool(
  "get_document",
  "Inspect active document, layers, history and selection",
  "document.inspect",
  {},
  true,
);
tool(
  "create_layer",
  "Add an empty layer in the active document",
  "layer.new.layer",
  { name: z.string().trim().min(1).max(128) },
);
tool("undo", "Undo the most recent edit, including manual edits", "edit.undo");
tool("redo", "Redo the last undone edit", "edit.redo");
if (env.HORIX_PREVIEW === "1") {
  server.registerTool(
    "horix_get_preview",
    {
      description:
        "Share the entire HORIX window including panels with the assistant",
      inputSchema: {},
      annotations: { readOnlyHint: true },
    },
    async () => {
      const { base64 } = await request("ui.screenshot", {});
      if (!base64?.startsWith("iVBOR")) throw Error("Missing PNG");
      return {
        content: [{ type: "image", data: base64, mimeType: "image/png" }],
      };
    },
  );
}
server.connect(new StdioServerTransport());
