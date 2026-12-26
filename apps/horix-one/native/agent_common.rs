//! Shared local transport. Only structured primitives cross the boundary.
use serde_json::{json, Value};
use std::{env, fs, path::{Path,PathBuf}, time::{Duration,SystemTime,UNIX_EPOCH}, io::Write};
pub type Result<T> = std::result::Result<T,String>;
pub fn home() -> Result<PathBuf> {
    env::var_os(if cfg!(windows) {"USERPROFILE"} else {"HOME"}).map(PathBuf::from)
        .filter(|p|p.is_absolute()).ok_or_else(||"Home folder unavailable".into())
}
pub fn state() -> Result<PathBuf> {
    let dir=home()?.join(".horix-one").join("agents");
    let mut builder=fs::DirBuilder::new();
    #[cfg(unix)] {use std::os::unix::fs::DirBuilderExt;builder.mode(0o700);}
    builder.recursive(true).create(&dir).map_err(|e|e.to_string())?;
    Ok(dir)
}
pub fn stamp()->u128 {SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_nanos()}
pub fn write(path:&Path,bytes:&[u8])->Result<()> {
    let tmp=path.with_extension(format!("{}-{}.tmp",std::process::id(),stamp()));
    let mut opts=fs::OpenOptions::new();
    #[cfg(unix)] {use std::os::unix::fs::OpenOptionsExt;opts.mode(0o600);}
    let mut f=opts.create_new(true).write(true).open(&tmp).map_err(|e|e.to_string())?;
    let result=f.write_all(bytes).and_then(|_|f.sync_all());
    drop(f);
    if let Err(e)=result.and_then(|_|fs::rename(&tmp,path)){
        let _=fs::remove_file(tmp);return Err(e.to_string())
    }
    Ok(())
}
pub fn recent(path:&Path,seconds:u64)->bool {
    fs::metadata(path).and_then(|m|m.modified()).ok().and_then(|m|m.elapsed().ok())
        .is_some_and(|age|age<Duration::from_secs(seconds))
}
pub fn tool()->Value {
    let size=json!({"type":"integer","minimum":1,"maximum":4096});
    let pos=json!({"type":"integer","minimum":0,"maximum":4095});
    let color=json!({"type":"string","pattern":"^#[0-9a-fA-F]{6}$"});
    json!({"name":"horix_design",
      "description":"Create a new drawing in the running HORIX One Vector editor from the user's brief. Compose back-to-front in pixels. Start with a background rectangle. Use a separate box per line of text. Do not write files or code. Returns only after the editor imports the drawing. User saves from HORIX.",
      "annotations":{"readOnlyHint":false,"destructiveHint":false,"openWorldHint":false},
      "inputSchema":{"type":"object","required":["width","height","layers"],"additionalProperties":false,
       "properties":{"width":size,"height":size,"layers":{"type":"array","minItems":1,"maxItems":128,
       "items":{"type":"object","additionalProperties":false,"required":["kind","x","y","w","h","color"],"properties":{
       "kind":{"type":"string","enum":["rect","ellipse","text"]},"x":pos,"y":pos,"w":size,"h":size,
       "color":color,"endColor":color,"name":{"type":"string","maxLength":64},
       "text":{"type":"string","maxLength":256},"bold":{"type":"boolean"},"size":size,
       "align":{"type":"string","enum":["Center","Near","Far"]}}}}}}})
}
fn number(v:&Value,k:&str,min:u64,max:u64)->Result<u64>{
    v[k].as_u64().filter(|n|*n>=min && *n<=max).ok_or_else(||format!("Invalid {k}"))
}
fn color(v:&Value)->Result<&str>{
    v.as_str().filter(|s|s.len()==7&&s.starts_with('#')&&s.as_bytes()[1..].iter().all(u8::is_ascii_hexdigit))
        .ok_or_else(||"Use #RRGGBB colors".into())
}
fn escape(s:&str)->String {
    s.replace('&',"&amp;").replace('<',"&lt;").replace('>',"&gt;").replace('"',"&quot;").replace('\'',"&apos;")
}
pub fn render(v:&Value)->Result<String>{
    let width=number(v,"width",1,4096)?;
    let height=number(v,"height",1,4096)?;
    let layers=v["layers"].as_array().filter(|a|!a.is_empty()&&a.len()<=128).ok_or("Use 1 to 128 layers")?;
    let mut svg=format!(r#"<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">"#);
    for (i,l) in layers.iter().enumerate(){
        let x=number(l,"x",0,width-1)?;
        let y=number(l,"y",0,height-1)?;
        let w=number(l,"w",1,width-x)?;
        let h=number(l,"h",1,height-y)?;
        let c=color(&l["color"])?;
        let fill=if l.get("endColor").is_some(){
            let end=color(&l["endColor"])?;
            svg.push_str(&format!(r#"<defs><linearGradient id="g{i}" x2="100%" y2="100%"><stop stop-color="{c}" offset="0"/><stop stop-color="{end}" offset="1"/></linearGradient></defs>"#));
            format!("url(#g{i})")
        }else{c.to_owned()};
        let name:String=l["name"].as_str().unwrap_or("layer").chars().take(64).map(|ch|if ch.is_ascii_alphanumeric(){ch}else{'_'}).collect();
        let attr=format!(r#"id="L{i}_{name}" fill="{fill}""#);
        let cx=x as f64+w as f64/2.;
        let cy=y as f64+h as f64/2.;
        match l["kind"].as_str(){
            Some("rect")=>svg.push_str(&format!(r#"<rect {attr} x="{x}" y="{y}" width="{w}" height="{h}"/>"#)),
            Some("ellipse")=>svg.push_str(&format!(r#"<ellipse {attr} cx="{cx}" cy="{cy}" rx="{}" ry="{}"/>"#,w as f64/2.,h as f64/2.)),
            Some("text")=>{
                let text=l["text"].as_str().filter(|t|!t.trim().is_empty()&&t.chars().count()<=256&&!t.chars().any(char::is_control)).ok_or("Invalid text")?;
                let size=if l.get("size").is_some(){number(l,"size",1,4096)?}else{48}.min(h);
                let weight=if l["bold"]==true{700}else{400};
                let (anchor,left)=match l["align"].as_str(){Some("Near")=>("start",x as f64),Some("Far")=>("end",(x+w) as f64),_=>("middle",cx)};
                let baseline=cy+size as f64*0.34;
                svg.push_str(&format!(r#"<text {attr} x="{left}" y="{baseline}" font-family="Arial" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{}</text>"#,escape(text)));
            },
            _=>return Err("Unsupported shape".into()),
        }
    }
    svg.push_str("</svg>");
    Ok(svg)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn design_is_data(){
        let mut a=json!({"width":1080,"height":1350,"layers":[{"kind":"text","x":5,"y":10,"w":500,"h":90,"color":"#AA0033","text":"فكرة <script/> &"}]});
        let svg=render(&a).unwrap();
        assert!(svg.contains("فكرة &lt;script/&gt; &amp;"));
        a["layers"][0]["w"]=json!(1080);
        assert!(render(&a).is_err());
        a["layers"][0]["w"]=json!(20);
        a["layers"][0]["color"]=json!("url(file:///x)");
        assert!(render(&a).is_err());
        assert!(render(&json!({"width":0})).is_err());
    }
}
