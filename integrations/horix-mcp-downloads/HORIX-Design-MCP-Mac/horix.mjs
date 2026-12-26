import {createServer} from 'node:net';
import {randomUUID} from 'node:crypto';
import {setTimeout as delay} from 'node:timers/promises';
import {basename} from 'node:path';
import {fileURLToPath} from 'node:url';
let live=null;
async function createDesign(args){
 const port=await new Promise((ok,fail)=>{
 const socket=createServer();
 socket.once('error',fail);
 socket.listen(0,'127.0.0.1',()=>{const p=socket.address().port;socket.close(()=>ok(p))});
 });
 const dir=join(fileURLToPath(new URL('.',import.meta.url)),'HORIX','Sessions',randomUUID());
 const connection={version:1,dir,port,tokenFile:join(dir,'agent-control.token')};
 const result=design(args,true,connection);
 live=connection;
 let reason='Editor is starting';
 for(let i=0;i<20;i++){
 await delay(600);
 if(connection.failure){reason=connection.failure;break}
 if(!existsSync(connection.tokenFile))continue;
 try{
 const doc=await request('engine.execute',{command:'document.inspect',params:{}});
 if(doc.historySource?.name===basename(result.psd)&&doc.width===args.width&&doc.height===args.height){
 return {...result,verified:true,openedLayers:doc.layers.length,width:doc.width,height:doc.height};
 }
 reason='Waiting for matching document';
 }catch(e){reason=e.message}
 }
 return {...result,verified:false,reason};
}
import {designTool,design} from './design.mjs';
import { createConnection } from "node:net";
import { readFileSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { homedir } from "node:os";
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

const env = process.env;
const settings =
  env.HORIX_SETTINGS || (process.platform==="win32" && join(homedir(),"Desktop","HORIX-Data")) ||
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
  if (!live && !existsSync(file))
    throw Error(
      "Open HORIX, enable Allow Agent Control and set Control Port. Check HORIX_SETTINGS.",
    );
  const { version, port, tokenFile } = live ?? JSON.parse(readFileSync(file, "utf8"));
  if (
    version !== 1 ||
    !Number.isInteger(port) ||
    port < 1 ||
    port > 65535 ||
    resolve(tokenFile) !== resolve(live?.dir??settings, "agent-control.token")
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


import {createInterface} from 'node:readline';
const commands=new Map(), tools=[];
function add(key,description,command,readOnlyHint=false){
 const name='horix_'+key;
 const layer=key==='create_layer';
 commands.set(name,command);
 tools.push({name,description,annotations:{readOnlyHint,destructiveHint:!readOnlyHint,openWorldHint:false},
 inputSchema:{type:'object',additionalProperties:false,properties:layer?{name:{type:'string',minLength:1,maxLength:128}}:{},required:layer?['name']:[]}});
}
add('get_document','Inspect active Pixel document and layers','document.inspect',true);
add('create_layer','Add an empty named layer to active document','layer.new.layer');
add('undo','Undo last edit, including manual edits','edit.undo');
add('redo','Redo last undone edit','edit.redo');
if(env.HORIX_PREVIEW==='1')add('get_preview','Share entire HORIX window as PNG','ui.screenshot',true);
tools.push(designTool);commands.set(designTool.name,"design");function message(text,isError=false){return {content:[{type:'text',text}],isError}}
async function invoke({name,arguments:args={}}){
 try{
 const command=commands.get(name);if(command==="design")return message(JSON.stringify(await createDesign(args)));
 if(!args||typeof args!=='object'||Array.isArray(args))throw Error('Expected object');
 if(name==='horix_create_layer'){
 if(Object.keys(args).length!==1||typeof args.name!=='string'||!args.name.trim()||args.name.length>128)throw Error('Expected layer name (1-128 characters)');
 args.name=args.name.trim();
 }else if(Object.keys(args).length)throw Error('Unexpected arguments');
 if(command==='ui.screenshot'){
 const {base64}=await request(command,{});
 if(!base64?.startsWith('iVBOR'))throw Error('Missing PNG');
 return {content:[{type:'image',mimeType:'image/png',data:base64}]};
 }
 return message(JSON.stringify(await request('engine.execute',{command,params:args}))??'null');
 }catch(e){return message(e.message,true)}
}
const versions=['2025-11-25','2025-06-18','2025-03-26','2024-11-05'];
for await(const line of createInterface({input:process.stdin})){
 let id=null;
 const send=data=>console.log(JSON.stringify({jsonrpc:'2.0',id,...data}));
 const fail=(code,message)=>send({error:{code,message}});
 let req;
 try{req=JSON.parse(line)}catch{fail(-32700,'Parse error');continue}
 if(req?.jsonrpc!=='2.0'||typeof req.method!=='string'){fail(-32600,'Invalid request');continue}
 if(!Object.hasOwn(req,'id'))continue;
 id=req.id;
 const p=req.params;
 switch(req.method){
 case 'initialize':send({result:{protocolVersion:versions.includes(p?.protocolVersion)?p.protocolVersion:versions[0],capabilities:{tools:{}},serverInfo:{name:'horix-local',version:'0.3.0'}}});break;
 case 'ping':send({result:{}});break;
 case 'tools/list':send({result:{tools}});break;
 case 'tools/call':if(!commands.has(p?.name))fail(-32602,'Unknown tool');else send({result:await invoke(p)});break;
 default:fail(-32601,'Unknown method');
 }
}


