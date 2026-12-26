import { preview } from "./preview.mjs";
import { mkdtempSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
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
import { apps, connect, current, ownsPort } from "./desktop.mjs";
import { setup } from "./setup.mjs";
import { once } from "node:events";
function photoWindow() {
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
  return { port, token };
}
const enabled = Object.keys(apps).filter(
  (a) => env["HORIX_" + a.toUpperCase()],
);
const legacy = !enabled.length || !!env.HORIX_SETTINGS;
async function request(app, method, params) {
  const session =
    app === "photo" && !enabled.includes(app) ? photoWindow() : current(app);
  const { port, token } = session;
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
    socket.write(
      JSON.stringify({
        id,
        method,
        params,
        ...(app === "cut" ? { token } : {}),
      }) + "\n",
    );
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
    if (session.child) {
      await once(socket, "connect");
      if (!ownsPort(session))
        throw Error("Listener no longer belongs to HORIX");
      if (app !== "cut") await call(1, "auth", { token });
      return await call(2, method, params);
    }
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

const server = new McpServer({ name: "horix-local", version: "0.2.2" });
function register(
  name,
  description,
  inputSchema,
  perform,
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
      const result = await perform(args);
      return { content: [{ type: "text", text: JSON.stringify(result) }] };
    },
  );
}
if (enabled.length)
  register(
    "connect",
    "Launch the configured desktop editor in a new local session. Use only with user consent.",
    { app: z.enum(enabled) },
    async ({ app }) => {
      await connect(app);
      // Cut opens its port before initializing the timeline. Only retry a read.
      if (app === "cut") {
        for (let attempt = 0; ; attempt++) {
          try {
            await request(app, "engine.execute", { command: "sequence.inspect", params: {} });
            break;
          } catch (error) {
            if (attempt >= 20 || !error.message.includes("still starting")) throw error;
            await new Promise(resolve => setTimeout(resolve, 500));
          }
        }
      }
      return { app, connected: true };
    },
  );
const coord = z.number().min(-50000).max(50000),
  dim = z.number().int().min(1).max(8192);
const box = { width: dim, height: dim },
  point = { x: coord, y: coord },
  name = z.string().trim().min(1).max(128);
const text = z.string().min(1).max(4096),
  size = z.number().positive().max(1024);
const seconds = z.number().min(0).max(86400),
  id = z.number().int().positive();
const color = z.string().regex(/^#[0-9a-fA-F]{6}$/);
for (const app of new Set([...enabled, ...(legacy ? ["photo"] : [])])) {
  const prefix = app === "photo" ? "" : app + "_";
  const tool = (
    suffix,
    desc,
    command,
    schema = {},
    map = (args) => args,
    read = false,
  ) =>
    register(
      prefix + suffix,
      app + ": " + desc,
      schema,
      (args) => request(app, "engine.execute", { command, params: map(args) }),
      read,
    );
  tool("undo", "Undo last edit, including manual changes", "edit.undo");
  tool("redo", "Redo last undone edit", "edit.redo");
  if (app === "photo" || app === "vectors") {
    tool(
      "get_document",
      "Inspect active document and selection",
      "document.inspect",
      {},
      undefined,
      true,
    );
    tool("new", "Create a new document", "file.new", box);
    tool(
      "text",
      "Add editable text",
      app === "photo" ? "type.create" : "text.create",
      { ...point, text, size },
    );
  }
  if (app === "photo") {
    tool("select_layer", "Select layer by document ID", "layer.select", {
      layer: id,
    });
    tool("duplicate", "Duplicate active layer", "layer.duplicate");
    tool(
      "remove_background",
      "Mask the subject on active layer if segmentation is available",
      "layer.removeBackground",
    );
    tool("create_layer", "Add empty layer", "layer.new.layer", { name });
    tool(
      "layer",
      "Update active layer visibility, name or opacity",
      "layer.setProps",
      {
        name: name.optional(),
        visible: z.boolean().optional(),
        opacity: z.number().min(0).max(1).optional(),
      },
    );
    tool("edit_text", "Replace active text layer content", "type.edit", {
      text,
    });
    tool(
      "brightness",
      "Adjust brightness and contrast on active pixels",
      "image.adjustments.brightnessContrast",
      {
        brightness: z.number().min(-150).max(150),
        contrast: z.number().min(-50).max(100),
      },
    );
    tool("blur", "Gaussian blur active pixels", "filter.blur.gaussianBlur", {
      radius: z.number().min(0.1).max(100),
    });
    tool("invert", "Invert active pixels", "image.adjustments.invert");
    tool("resize", "Resize active image in pixels", "image.imageSize", box);
  }
  if (app === "vectors") {
    tool("select", "Select existing objects by ID", "select.set", {
      ids: z.array(id).min(1).max(500),
    });
    tool("scale", "Scale selected objects in percent", "object.scale", {
      sx: z.number().positive().max(1000),
      sy: z.number().positive().max(1000),
    });
    tool(
      "rotate",
      "Rotate selection counterclockwise in degrees",
      "object.rotate",
      { angle: z.number().min(-360).max(360) },
    );
    tool("group", "Group selected objects", "object.group");
    for (const shape of ["rectangle", "ellipse"])
      tool(shape, "Draw " + shape, "shape." + shape, { ...point, ...box });
    tool("path", "Draw an SVG path using d path data", "path.create", {
      d: z
        .string()
        .min(1)
        .max(8000)
        .regex(/^[Mm][MmZzLlHhVvCcSsQqTtAaEe0-9+.,\s-]+$/),
    });
    tool("fill", "Set fill on current selection", "paint.setFill", { color });
    tool("move", "Move selected objects", "object.move", {
      dx: coord,
      dy: coord,
    });
    tool("edit_text", "Replace text by object id", "text.setText", {
      id,
      text,
    });
  }
  if (app === "motion") {
    tool(
      "inspect",
      "Inspect active composition",
      "comp.info",
      {},
      undefined,
      true,
    );
    tool("new", "Create composition", "comp.new", {
      name,
      ...box,
      duration: z.number().min(1).max(3600),
    });
    tool("text", "Create text layer", "layer.newText", { text, size });
    tool("time", "Seek composition in seconds", "time.set", { time: seconds });
    tool(
      "opacity_key",
      "Keyframe layer opacity in composition seconds",
      "prop.addKey",
      { layer: id, time: seconds, value: z.number().min(0).max(100) },
      (args) => ({ ...args, path: "transform/opacity", timeBase: "comp" }),
    );
  }
  if (app === "cut") {
    tool(
      "inspect",
      "Inspect active sequence",
      "sequence.inspect",
      {},
      undefined,
      true,
    );
    tool(
      "split",
      "Split clips at sequence time in seconds",
      "sequence.addEdit",
      { seconds },
      ({ seconds }) => ({ seconds }),
    );
    tool(
      "marker",
      "Add named program marker at time in seconds",
      "markers.add",
      { seconds, name },
      ({ seconds, name }) => ({ name, target: "program", seconds }),
    );
  }
  if (env.HORIX_PREVIEW === "1") {
    server.registerTool(
      "horix_" + prefix + "get_preview",
      {
        description:
          "Share the full " +
          app +
          " window including panels with the AI client",
        inputSchema: {},
        annotations: { readOnlyHint: true },
      },
      async () => {
        let data;
        if (app === "cut") {
          const dir = mkdtempSync(join(tmpdir(), "horix-preview-"));
          try {
            const path = join(dir, "preview.png");
            await request(app, "ui.screenshot", { path });
            if (statSync(path).size > 16000000)
              throw Error("Screenshot too large");
            data = readFileSync(path).toString("base64");
          } finally {
            rmSync(dir, { recursive: true, force: true });
          }
        } else {
          const image = await request(
            app,
            "ui.screenshot",
            app === "motion" ? { base64: true } : {},
          );
          data = image.base64 || image.png;
        }
        if (!data?.startsWith("iVBOR")) throw Error("No PNG returned");
        return { content: [preview(data)] };
      },
    );
  }
}
if (process.argv.includes("--config") || process.argv.includes("--setup"))
  setup().catch((e) => {
    console.error(e.message);
    process.exitCode = 1;
  });
else server.connect(new StdioServerTransport());
