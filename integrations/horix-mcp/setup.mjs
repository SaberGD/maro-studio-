import { resolve, dirname, join } from "node:path";
import { writeFileSync, mkdtempSync } from "node:fs";
import { createInterface } from "node:readline/promises";
import { apps, executable } from "./desktop.mjs";
export async function setup() {
  const env = {};
  const command = process.execPath,
    args = [resolve(process.argv[1])];
  const json = () =>
    JSON.stringify({ mcpServers: { horix: { command, args, env } } }, null, 2);
  if (!process.argv.includes("--setup")) {
    if (process.argv[3]) env.HORIX_SETTINGS = resolve(process.argv[3]);
    console.log(json());
    return;
  }
  const rl = createInterface({ input: process.stdin, output: process.stdout });
  try {
    console.log(
      "HORIX Connect | Saber Group\nChoose only trusted HORIX desktop programs. Skip any with Enter.\nNo system settings are changed.",
    );
    for (const app of Object.keys(apps)) {
      while (true) {
        let path = (
          await rl.question("HORIX " + app + " (full path to .exe or .app): ")
        )
          .trim()
          .replace(/^["']|["']$/g, "");
        if (!path) break;
        if (process.platform === "darwin")
          path = path.replaceAll("\\ ", " ").replace(/\/$/, "");
        try {
          env["HORIX_" + app.toUpperCase()] = executable(path);
          break;
        } catch (e) {
          console.log(e.message);
        }
      }
    }
    if (!Object.keys(env).length) throw Error("No editors selected");
    if (
      (
        await rl.question(
          "Allow sharing full editor previews with your AI client? [y/N] ",
        )
      ).toLowerCase() === "y"
    )
      env.HORIX_PREVIEW = "1";
  } finally {
    rl.close();
  }
  const toml = [
    "[mcp_servers.horix]",
    "command = " + JSON.stringify(command),
    "args = " + JSON.stringify(args),
    "[mcp_servers.horix.env]",
    ...Object.entries(env).map(([k, v]) => k + " = " + JSON.stringify(v)),
  ].join("\n");
  const dir = mkdtempSync(join(dirname(args[0]), "settings-"));
  writeFileSync(join(dir, "claude-antigravity.json"), json() + "\n");
  writeFileSync(join(dir, "codex.toml"), toml + "\n");
  console.log(
    "Configuration snippets saved in " +
      dir +
      "\nMerge the relevant section into your client configuration and restart it. See README.md.",
  );
}
