import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:net";
import { createInterface } from "node:readline";
import { createHmac } from "node:crypto";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {spawn} from 'node:child_process';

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
  const child=spawn(process.execPath,['horix.mjs'],{env:{...process.env,HORIX_SETTINGS:dir,HORIX_PREVIEW:'1'}});
 t.after(()=>{child.kill();tcp.close();rmSync(dir,{recursive:true})});
 const lines=createInterface({input:child.stdout})[Symbol.asyncIterator]();
 let id=0;
 async function rpc(method,params={}){
 child.stdin.write(JSON.stringify({jsonrpc:'2.0',id:++id,method,params})+'\n');
 return JSON.parse((await lines.next()).value).result;
 }
 const call=(key,args={})=>rpc('tools/call',{name:'horix_'+key,arguments:args});
 assert((await rpc('initialize')).capabilities.tools);
 assert.equal((await rpc('tools/list')).tools.length,6);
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


