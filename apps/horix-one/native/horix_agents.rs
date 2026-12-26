use super::{One,Persona,ACCENT,BACKGROUND};
#[allow(dead_code)]
#[path="agent_common.rs"] mod common;
use common::*;
use std::{env,fs,path::{Path,PathBuf},process::Command,time::{Duration,Instant}};
use serde_json::{Value,json};

const AGENTS:[(&str,&str);3]=[("code","Claude Code"),("desktop","Claude Desktop"),("cursor","Cursor")];
const KEY:&str="horix-one";

fn profile(agent:&str)->Result<PathBuf>{
    let home=home()?;
    match agent {
        "code"=>Ok(env::var_os("CLAUDE_CONFIG_DIR").map(PathBuf::from).unwrap_or(home).join(".claude.json")),
        "cursor"=>Ok(home.join(".cursor/mcp.json")),
        "desktop"=>{
            #[cfg(windows)]
            let base={
                let standard=PathBuf::from(env::var_os("APPDATA").ok_or("Missing AppData")?).join("Claude");
                let packaged=home.join("AppData/Local/Packages/Claude_pzs8sxrjxfjjc/LocalCache/Roaming/Claude");
                if packaged.is_dir()&&!standard.join("claude_desktop_config.json").exists(){packaged}else{standard}
            };
            #[cfg(not(windows))]
            let base=home.join("Library/Application Support/Claude");
            Ok(base.join("claude_desktop_config.json"))
        }
        _=>Err("Unknown agent".into())
    }
}
fn helper()->Result<PathBuf>{
    let exe=env::current_exe().map_err(|e|e.to_string())?
        .with_file_name(if cfg!(windows){"horix-agent.exe"}else{"horix-agent"});
    if !exe.is_file(){return Err("Missing HORIX agent. Restore the complete desktop package.".into())}
    Ok(exe)
}
fn update_json(path:&Path,entry:&Value,remove:bool)->Result<()> {
    let original=match fs::read(path){
        Ok(bytes)=>Some(bytes),Err(e) if e.kind()==std::io::ErrorKind::NotFound=>None,
        Err(e)=>return Err(e.to_string())
    };
    let mut cfg:Value=match &original{
        Some(bytes)=>serde_json::from_slice(bytes.strip_prefix(&[239,187,191]).unwrap_or(bytes))
            .map_err(|_|"Invalid JSON in agent settings. Nothing changed.")?,
        None=>json!({})
    };
    let map=cfg.as_object_mut().ok_or("Expected JSON object in settings")?
        .entry("mcpServers").or_insert_with(||json!({})).as_object_mut().ok_or("Invalid mcpServers")?;
    if let Some(old)=map.get(KEY){
        if old!=entry{return Err("Another horix-one entry exists. Disconnect it in the previous install first.".into())}
        if !remove{return Ok(())}
    }else if remove{return Ok(())}
    if remove{map.remove(KEY);}else{map.insert(KEY.to_string(),entry.clone());}
    fs::create_dir_all(path.parent().ok_or("Missing settings folder")?).map_err(|e|e.to_string())?;
    if let Some(bytes)=original{
        if fs::read(path).map_err(|e|e.to_string())?!=bytes{return Err("Settings changed. Retry.".into())}
        let backup=path.with_extension("json.horix-backup");
        if !backup.exists(){write(&backup,&bytes)?;}
    }else if path.exists(){return Err("Settings changed. Retry.".into())}
    write(path,&serde_json::to_vec_pretty(&cfg).map_err(|e|e.to_string())?)
}
fn code(entry:&Value,remove:bool)->Result<()>{
    let path=profile("code")?;
    if path.exists(){
        let cfg:Value=serde_json::from_slice(&fs::read(path).map_err(|e|e.to_string())?)
            .map_err(|_|"Cannot verify Claude Code config")?;
        let old=&cfg["mcpServers"][KEY];
        if !old.is_null(){
            if old["command"]!=entry["command"]||old["args"]!=entry["args"]{
                return Err("Another horix-one entry exists in Claude Code".into())
            }
            if !remove{return Ok(())}
        }else if remove{return Ok(())}
    }else if remove{return Ok(())}
    let name=if cfg!(windows){"claude.exe"}else{"claude"};
    let mut paths=vec![home()?.join(".local/bin").join(name)];
    if !cfg!(windows){paths.extend([PathBuf::from("/opt/homebrew/bin/claude"),PathBuf::from("/usr/local/bin/claude")]);}
    let bin=paths.into_iter().find(|p|p.is_file()).ok_or("Install the native Claude Code CLI first")?;
    let mut cmd=Command::new(bin);
    #[cfg(windows)] {use std::os::windows::process::CommandExt;cmd.creation_flags(0x08000000);}
    cmd.current_dir(home()?);
    if remove{cmd.args(["mcp","remove","--scope","user",KEY]);}
    else{cmd.args(["mcp","add-json","--scope","user",KEY]).arg(entry.to_string());}
    if !cmd.output().map_err(|e|e.to_string())?.status.success(){
        return Err("Claude Code rejected registration. Check the installed CLI and existing MCP names.".into())
    }
    Ok(())
}
fn configure(agent:&str,remove:bool)->Result<()>{
    let dir=state()?;
    let marker=dir.join(agent);
    let entry=json!({"command":helper()?,"args":[agent]});
    if remove&&marker.exists(){fs::remove_file(&marker).map_err(|e|e.to_string())?;}
    let _=fs::remove_file(dir.join(format!("{agent}.seen")));
    if agent=="code"{code(&entry,remove)?;}else{update_json(&profile(agent)?,&entry,remove)?;}
    if !remove{write(&marker,b"enabled")?;}
    Ok(())
}

#[derive(Default)]
pub(super) struct Panel {
    pub(super) open:bool,
    selected:usize,
    busy:Option<std::thread::JoinHandle<Result<()>>>,
    message:String,
    next:Option<Instant>,
    tick:u32,
    registered:bool,
    seen:bool,
}
impl One{
    pub(super) fn agent_panel(&mut self,ctx:&egui::Context){
        let panel=&mut self.agent;
        if panel.busy.as_ref().is_some_and(|t|t.is_finished()){
            panel.message=match panel.busy.take().unwrap().join(){
                Ok(Ok(()))=>"Settings updated. Start a fresh local session or restart your agent.".into(),
                Ok(Err(e))=>e,Err(_)=>"Agent setup failed".into()
            };
            panel.next=None;
        }
        ctx.request_repaint_after(Duration::from_millis(500));
        if panel.next.is_none_or(|n|Instant::now()>=n){
            panel.next=Some(Instant::now()+Duration::from_millis(450));
            panel.tick=panel.tick.wrapping_add(1);
            if let Ok(dir)=state(){
                let key=AGENTS[panel.selected].0;
                panel.registered=dir.join(key).exists();
                panel.seen=panel.registered&&dir.join(format!("{key}.seen")).is_file();
                if AGENTS.iter().any(|(a,_)|dir.join(a).is_file()){
                    if panel.tick%5==1{let _=write(&dir.join("alive"),b"running");}
                    self.agent_job(&dir);
                }
            }
        }
        let p=&mut self.agent;
        if !p.open{return}
        egui::Area::new(egui::Id::unique("horix-agent-panel"))
            .order(egui::Order::Foreground)
            .anchor(egui::Align2::CENTER_TOP,egui::vec2(0.,46.))
            .show(ctx,|ui|{
                egui::Frame::NONE.fill(BACKGROUND).corner_radius(12.).inner_margin(16)
                    .stroke(egui::Stroke::new(1.,ACCENT)).show(ui,|ui|{
                    ui.set_width(360.);
                    ui.horizontal(|ui|{
                        ui.heading("Connect AI Agent");
                        if ui.button("Close").clicked(){p.open=false;}
                    });
                    ui.label("Allow this agent to create new Vector drawings. Your other documents stay untouched.");
                    ui.add_space(8.);
                    for (i,(_,label)) in AGENTS.iter().enumerate(){
                        if ui.selectable_label(p.selected==i,*label).clicked()&&p.busy.is_none(){
                            p.selected=i;p.next=None;p.registered=false;p.seen=false;p.message.clear();
                        }
                    }
                    ui.separator();
                    let key=AGENTS[p.selected].0;
                    ui.label(if p.seen{"Agent discovered HORIX tools"}else if p.registered{"Registered · waiting for tool discovery"}else{"Not registered"});
                    if p.busy.is_some(){ui.label("Updating settings…");}
                    else{
                        ui.horizontal(|ui|{
                            for (remove,label) in [(false,"Connect"),(true,"Disconnect")]{
                                if ui.button(label).clicked(){
                                    p.busy=Some(std::thread::spawn(move||configure(key,remove)));
                                    p.message.clear();
                                }
                            }
                        });
                    }
                    if !p.message.is_empty(){ui.label(p.message.as_str());}
                    ui.label("Keep HORIX open. In your local agent try:");
                    let prompt="Use horix_design to create a 1080 × 1350 burgundy poster with the headline Design Workshop and a geometric illustration.";
                    ui.label(prompt);
                    if ui.button("Copy prompt").clicked(){ctx.copy_text(prompt.into());}
                });
            });
    }
    fn agent_job(&mut self,dir:&Path){
        let Ok(entries)=fs::read_dir(dir) else{return};
        for file in entries.flatten(){
            let path=file.path();
            if path.extension().and_then(|s|s.to_str())!=Some("job"){continue}
            let claimed=path.with_extension("processing");
            if fs::rename(&path,&claimed).is_err(){continue}
            let result=(||->Result<Value>{
                let meta=fs::symlink_metadata(&claimed).map_err(|e|e.to_string())?;
                if !meta.is_file()||meta.len()>262144||!recent(&claimed,22){return Err("Expired or invalid design".into())}
                let data:Value=serde_json::from_slice(&fs::read(&claimed).map_err(|e|e.to_string())?).map_err(|e|e.to_string())?;
                let key=data["agent"].as_str().ok_or("Missing agent")?;
                if !AGENTS.iter().any(|(k,_)|*k==key)||!dir.join(key).is_file(){return Err("Agent disconnected".into())}
                let args=&data["args"];
                let svg=render(args)?;
                let title=format!("HORIX-{}.svg",stamp());
                self.vector.open_bytes(&title,svg.as_bytes()).map_err(|e|format!("Vector import failed: {e}"))?;
                self.switch(Persona::Vector);
                Ok(json!({"opened":title,"width":args["width"],"height":args["height"],"elements":args["layers"].as_array().map(Vec::len)}))
            })();
            let _=fs::remove_file(&claimed);
            if !recent(&path.with_extension("reply"),30){
                let _=write(&path.with_extension("reply"),result.unwrap_or_else(|e|json!({"error":e})).to_string().as_bytes());
            }
            break;
        }
    }
}
