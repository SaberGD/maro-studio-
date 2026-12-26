//! Local stdio MCP executable bundled alongside HORIX One.
#[allow(dead_code)]
#[path="agent_common.rs"] mod common;
use serde_json::{Value,json};
use std::{fs,thread,time::Duration,io::{self,BufRead,Read,Write}};
use common::*;
fn send(agent:&str,args:&Value)->Result<Value>{
    render(args)?;
    let dir=state()?;
    if !dir.join(agent).is_file(){return Err("Connect this agent in HORIX One first".into())}
    if !recent(&dir.join("alive"),6){return Err("Open HORIX One and connect the agent".into())}
    let id=format!("{}-{}",std::process::id(),stamp());
    let req=dir.join(format!("{id}.job"));
    let reply=req.with_extension("reply");
    let body=json!({"agent":agent,"args":args}).to_string();
    if body.len()>262144{return Err("Design is too large".into())}
    write(&req,body.as_bytes())?;
    for _ in 0..240 {
        thread::sleep(Duration::from_millis(100));
        if let Ok(bytes)=fs::read(&reply){
            let _=fs::remove_file(&reply);
            let v:Value=serde_json::from_slice(&bytes).map_err(|e|e.to_string())?;
            if let Some(error)=v["error"].as_str(){return Err(error.into())}
            return Ok(v)
        }
    }
    let _=fs::remove_file(req);
    Err("No confirmation from HORIX. Check the window before retrying.".into())
}
fn rpc(agent:&str,v:Value)->Option<Value>{
    let id=v.get("id")?;
    let result=match v["method"].as_str(){
        Some("initialize")=>{
            let version=match v["params"]["protocolVersion"].as_str(){
                Some(s @ ("2024-11-05"|"2025-03-26"|"2025-06-18"|"2025-11-25"))=>s,
                _=>"2025-11-25"
            };
            json!({"protocolVersion":version,"serverInfo":{"name":"horix-one","version":"1.0.0"},"capabilities":{"tools":{}}})
        }
        Some("ping")=>json!({}),
        Some("tools/list")=>{
            if let Ok(dir)=state(){
                if dir.join(agent).is_file(){let _=write(&dir.join(format!("{agent}.seen")),b"ready");}
            }
            json!({"tools":[tool()]})
        }
        Some("tools/call") if v["params"]["name"]=="horix_design"=>{
            let (is_error,text)=match send(agent,&v["params"]["arguments"]){
                Ok(value)=>(false,value.to_string()),Err(e)=>(true,e)
            };
            json!({"isError":is_error,"content":[{"type":"text","text":text}]})
        }
        _=>return Some(json!({"jsonrpc":"2.0","id":id,"error":{"code":-32601,"message":"Unknown method or tool"}}))
    };
    Some(json!({"jsonrpc":"2.0","id":id,"result":result}))
}
fn main()->io::Result<()>{
    let agent=std::env::args().nth(1).unwrap_or_default();
    if !matches!(agent.as_str(),"desktop"|"code"|"cursor"){return Err(io::Error::other("Missing agent"))}
    let mut input=io::stdin().lock();
    let mut output=io::stdout().lock();
    loop {
        let mut line=Vec::new();
        if input.by_ref().take(1048577).read_until(b'\n',&mut line)?==0{break}
        if line.len()>1048576{return Err(io::Error::other("Request too large"))}
        let response=match serde_json::from_slice(&line){
            Ok(v)=>rpc(&agent,v),
            Err(_)=>Some(json!({"jsonrpc":"2.0","id":null,"error":{"code":-32700,"message":"Invalid JSON"}}))
        };
        if let Some(r)=response{writeln!(output,"{r}")?;output.flush()?;}
    }
    Ok(())
}
#[test]
fn handshake(){
    assert!(rpc("cursor",json!({"method":"notifications/initialized"})).is_none());
    assert_eq!(rpc("code",json!({"id":1,"method":"initialize"})).unwrap()["result"]["serverInfo"]["name"],"horix-one");
    assert_eq!(tool()["name"],"horix_design");
}
