# HORIX MCP downloads

The two packages offered on horix.si, released as `horix-mcp-v<VERSION>` by `.github/workflows/horix-mcp.yml`:

- `HORIX-MCP` (Windows): reads the document open in HORIX, adds layers, undoes and redoes.
- `HORIX-Design-MCP-Mac` (macOS): makes a layered PSD from a prompt and opens it in HORIX One.

`package.sh <folder>` zips them. `live.mjs <mcp.json> [design]` drives a real editor; the workflow runs it on
Windows and a Mac before a release. A new release needs a new `VERSION`, and the new links on horix.si
(`apps/sg-ps/hosting/download/{index,en}.html`, `.github/workflows/motion-site.yml`).
