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

export function matchesWindowsListener(rows, port, pid) {
  return rows.split(/\r?\n/).some((row) => {
    const fields = row.trim().split(/\s+/);
    return fields.length === 5 && fields[0] === "TCP" &&
      fields[1] === "127.0.0.1:" + port && fields[2] === "0.0.0.0:0" &&
      fields[4] === String(pid);
  });
}

// Check the local listener belongs to our child before sharing its one-session credential.
export function ownsPort({ child, port }) {
  if (child.exitCode !== null || child.signalCode !== null) return false;
  try {
    if (process.platform === "win32") {
      // Match the exact listening endpoint and PID, independent of PowerShell
      // modules, the UI language and the localized TCP state display text.
      const tool = join(process.env.SystemRoot, "System32/netstat.exe");
      const rows = execFileSync(tool, ["-ano", "-p", "tcp"], {
        timeout: 5000,
        maxBuffer: 8 * 1024 * 1024,
        stdio: ["ignore", "pipe", "ignore"],
        windowsHide: true,
      }).toString();
      return matchesWindowsListener(rows, port, child.pid);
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
