import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module'; import {spawn} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {fileURLToPath} from 'node:url';
const cwd=path.dirname(fileURLToPath(import.meta.url));
const integer={type:'integer'},str={type:'string'},color={type:'string',pattern:'^#[0-9a-fA-F]{6}$'};
export const designTool={name:'horix_design',description:'Create and open a NEW layered Photoshop PSD and PNG in HORIX from your design plan. Compose the prompt yourself. Use pixel boxes from top left in back-to-front order. First layer must be a full solid or gradient rectangle. Each text is one line, auto-fit, rasterized separately. Near is right in Arabic. Use English layer labels. No original files changed.',inputSchema:{type:'object',required:['width','height','layers'],properties:{width:integer,height:integer,layers:{type:'array',maxItems:60,items:{type:'object',required:['kind','x','y','w','h','color'],properties:{kind:{enum:['rect','ellipse','text'],type:'string'},name:str,x:integer,y:integer,w:integer,h:integer,color,endColor:color,text:str,size:integer,bold:{type:'boolean'},align:{type:'string',enum:['Near','Center','Far']},font:{type:'string',enum:['Arial','Segoe UI','Georgia','Impact','Tahoma']}}}}}}};
const cat=(...b)=>Buffer.concat(b),s=x=>Buffer.from(x,'ascii'),u=x=>{let b=Buffer.alloc(2);b.writeUInt16BE(x&65535);return b},i=x=>{let b=Buffer.alloc(4);b.writeInt32BE(x);return b},block=b=>cat(i(b.length),b);
export function design({width:W,height:H,layers},open=true,control=null){
const valid=(v,min,max)=>Number.isInteger(v)&&v>=min&&v<=max;
if(!valid(W,64,4096)||!valid(H,64,4096)||W*H>9000000||!Array.isArray(layers)||!valid(layers.length,1,60))throw Error('Canvas 64-4096, max 9MP, 1-60 layers');
let pixels=0;
layers=layers.map(({kind,name,x,y,w,h,color,endColor,text,size=60,font='Arial',bold=false,align='Center'},n)=>{
if(!valid(x,0,W-1)||!valid(y,0,H-1)||!valid(w,1,W-x)||!valid(h,1,H-y)||!['text','rect','ellipse'].includes(kind)||!/^#[a-f0-9]{6}$/i.test(String(color))||endColor!=null&&!/^#[a-f0-9]{6}$/i.test(String(endColor))||!valid(size,6,600)||!['Near','Center','Far'].includes(align)||!['Arial','Segoe UI','Georgia','Impact','Tahoma'].includes(font)||kind==='text'&&(typeof text!=='string'||!text.trim()||text.length>300))throw Error('Invalid layer or outside canvas: '+n);
if(!n&&(kind!=='rect'||w!==W||h!==H))throw Error('Begin with full canvas background');
pixels+=w*h;
return {kind,name:String(name||kind+' '+n).replace(/[^ -~]/g,'_').slice(0,64),x,y,w,h,color:String(color),endColor:endColor?String(endColor):null,text:kind==='text'?text:'',size,font,bold:!!bold,align};
});
if(pixels>26000000)throw Error('Reduce layer dimensions');
const id=randomUUID(),folder=path.join(cwd,'designs'),base=path.join(folder,id);
fs.mkdirSync(folder,{recursive:true});
fs.writeFileSync(base+'.json',JSON.stringify({width:W,height:H,layers},null,2));
const {createCanvas}=createRequire(import.meta.url)('@napi-rs/canvas');
const canvas=createCanvas(W,H),ctx=canvas.getContext('2d');
function raw(n,k){
 const l=layers[n];
 let c=ctx,w=W,h=H;
 if(l){
  w=l.w;h=l.h;
  const part=createCanvas(w,h);
  c=part.getContext('2d');
  if(l.endColor){
   const g=c.createLinearGradient(0,0,w,h);
   g.addColorStop(0,l.color);g.addColorStop(1,l.endColor);c.fillStyle=g;
  }else c.fillStyle=l.color;
  if(l.kind==='rect')c.fillRect(0,0,w,h);
  else if(l.kind==='ellipse'){c.beginPath();c.ellipse(w/2,h/2,w/2,h/2,0,0,Math.PI*2);c.fill()}
  else {
   const rtl=/[\u0600-\u06ff]/.test(l.text);
   const family=rtl?'Geeza Pro':l.font==='Segoe UI'?'Helvetica':l.font;
   let size=Math.min(l.size,Math.max(1,Math.floor(h*.78)));
   do{
    c.font=(l.bold?'bold ':'')+size+'px "'+family+'", Arial, sans-serif';
    if(c.measureText(l.text).width<=w*.98||size===1)break;
    size--;
   }while(true);
   c.direction=rtl?'rtl':'ltr';
   c.textAlign=l.align==='Center'?'center':(l.align==='Near')===rtl?'right':'left';
   c.textBaseline='middle';
   c.fillText(l.text,c.textAlign==='center'?w/2:c.textAlign==='left'?0:w,h/2);
  }
  ctx.drawImage(part,l.x,l.y);
 }else fs.writeFileSync(base+'.png',canvas.toBuffer('image/png'));
 const data=c.getImageData(0,0,w,h).data,out=Buffer.alloc(w*h*k);
 for(let c=0;c<k;c++)for(let j=c,o=c*w*h;j<data.length;j+=4)out[o++]=data[j];
 return out;
}
let records=[],planes=[];
for(let n=0;n<layers.length;n++){
const {x,y,w,h,name}=layers[n],len=w*h,buf=raw(n,4),chs=[];
for(let c=0;c<4;c++){chs.push(u(c===3?-1:c),i(len+2));planes.push(u(0),buf.subarray(c*len,(c+1)*len))}
let label=cat(Buffer.from([name.length]),s(name),Buffer.alloc((3-name.length%4)));
records.push(cat(i(y),i(x),i(y+h),i(x+w),u(4),...chs,s('8BIMnorm'),Buffer.from([255,0,0,0]),block(cat(i(0),i(0),label))));
}
const info=cat(u(layers.length),...records,...planes);
fs.writeFileSync(base+'.psd',cat(s('8BPS'),u(1),Buffer.alloc(6),u(3),i(H),i(W),u(8),u(3),i(0),i(0),block(cat(block(info),i(0))),u(0),raw(-1,3)));
if(open){
 const exe=process.env.HORIX_EXE || '/Applications/HORIX One.app/Contents/MacOS/HORIX One';
 fs.accessSync(exe);
 const workspace=control?.dir??base+'-workspace';
 fs.mkdirSync(workspace,{recursive:true});
 const flags=control?['--control',String(control.port),'--control-token-file',control.tokenFile]:[];
 const child=spawn(exe,[...flags,base+'.psd'],{cwd,env:{...process.env,PHOTOCRAFT_CONFIG_DIR:workspace},stdio:'ignore',detached:true});
 child.on('error',e=>{if(control)control.failure=e.message});
 child.unref();
}
return {psd:base+'.psd',png:base+'.png',layers:layers.length};
}




