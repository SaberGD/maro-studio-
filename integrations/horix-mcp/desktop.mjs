import { createServer } from "node:net";
import { once } from "node:events";
import { spawn, execFileSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { isAbsolute, join, basename } from "node:path";
import { existsSync, readdirSync } from "node:fs";
import { setTimeout as delay } from "node:timers/promises";

export const apps = {
  photo: "photocraft",
  vectors: "vectorcraft",
  motion: "effectcraft",
  cut: "filmcraft",
};
const sessions = new Map();
export function executable(input) {
  if (!isAbsolute(input)) throw Error("Use the full path to the editor");
  if (process.platform === "darwin" && input.endsWith(".app")) {
    const folder = join(input, "Contents/MacOS");
    const name = readdirSync(folder).find((n) => /^horix/i.test(n));
    if (!name) throw Error("No HORIX executable inside the app");
    input = join(folder, name);
  }
  if (!existsSync(input)) throw Error("Editor not found: " + basename(input));
  return input;
}

// Check the local listener belongs to our child before sharing its one-session credential.
export function ownsPort({ child, port }) {
  if (child.exitCode !== null || child.signalCode !== null) return false;
  try {
    if (process.platform === "win32") {
      const shell = join(
        process.env.SystemRoot,
        "System32/WindowsPowerShell/v1.0/powershell.exe",
      );
      return (
        execFileSync(
          shell,
          [
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            `(Get-NetTCPConnection -State Listen -LocalAddress 127.0.0.1 -LocalPort ${port} -ErrorAction SilentlyContinue).OwningProcess`,
          ],
          {
            timeout: 10000,
            stdio: ["ignore", "pipe", "ignore"],
            windowsHide: true,
          },
        )
          .toString()
          .trim() === String(child.pid)
      );
    }
    return (
      execFileSync(
        process.platform === "darwin" ? "/usr/sbin/lsof" : "/usr/bin/lsof",
        [
          "-nP",
          "-a",
          "-p",
          String(child.pid),
          "-iTCP@127.0.0.1:" + port,
          "-sTCP:LISTEN",
          "-t",
        ],
        { timeout: 3000, stdio: ["ignore", "pipe", "ignore"] },
      )
        .toString()
        .trim() === String(child.pid)
    );
  } catch {
    return false;
  }
}
export async function connect(app) {
  const existing = sessions.get(app);
  if (existing && ownsPort(existing)) return existing;
  if (
    existing &&
    existing.child.exitCode === null &&
    !existing.child.signalCode
  )
    throw Error(
      "Editor still starting or control unavailable. Close the editor before reconnecting.",
    );
  const path = executable(process.env["HORIX_" + app.toUpperCase()] || "");
  const listener = createServer();
  listener.listen(0, "127.0.0.1");
  await once(listener, "listening");
  const port = listener.address().port;
  const token = randomBytes(32).toString("hex");
  const env = { ...process.env };
  for (const key of Object.keys(env))
    if (/TOKEN|SECRET|PASSWORD|API_KEY|^HORIX_/i.test(key)) delete env[key];
  env[apps[app].toUpperCase() + "_CONTROL_TOKEN"] = token;
  await new Promise((resolve) => listener.close(resolve));
  const child = spawn(path, ["--control", String(port)], {
    env,
    stdio: "ignore",
    detached: true,
  });
  await once(child, "spawn");
  child.unref();
  const session = { child, port, token, app };
  sessions.set(app, session);
  const end = Date.now() + 25000;
  while (Date.now() < end) {
    await delay(500);
    if (ownsPort(session)) return session;
    if (child.exitCode !== null || child.signalCode) break;
  }
  throw Error(
    "Cannot verify HORIX control listener. Close other copies and check the executable and local permissions.",
  );
}
export function current(app) {
  const s = sessions.get(app);
  if (!s) throw Error("Call horix_connect first for " + app);
  return s;
}
