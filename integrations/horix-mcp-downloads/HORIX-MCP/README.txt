HORIX Local MCP | Pixel | Node.js 22+ 
Extract first. Run setup.cmd to generate mcp.json with paths for this computer.
setup.cmd asks for the HORIX-Data folder: it is beside HORIX.exe. Without setup.cmd run
node horix.mjs --config "D:\HORIX-Data" > mcp.json
Merge the horix entry into your client's mcpServers. In Claude Code use .mcp.json in the project folder and approve the project server.
In HORIX Pixel open a test document and enable Allow Agent Control under Preferences > AI Integrations. Set the Control Port (e.g. 7878; 0 is off). Keep agent-control.token private.
Try horix_get_document first, then horix_create_layer with name MCP Test. Undo/redo affect manual edits too. After any disconnect inspect before retry.
Optional HORIX_PREVIEW=1 enables sharing the entire window. Your agent may forward results to a cloud provider.
node --test test.mjs runs a simulated editor test. 
Based on SaberGD/maro-studio- branch horix-local-mcp, integrations/horix-mcp.
