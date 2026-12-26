import {design} from './design.mjs';
const layers=[],ink='#180e18',white='#fff3df',gold='#ffc46d';
function a(kind,name,x,y,w,h,color,more={}){layers.push({kind,name,x,y,w,h,color,...more})}
function t(name,text,y,h,size,color=white,font='Arial'){a('text',name,30,y,660,h,color,{text,size,bold:true,font})}
a('rect','Burgundy',0,0,720,900,'#310f25',{endColor:'#0c0b15'});
t('Brand','S A B E R    /    A C A D E M Y',34,38,17,gold);
a('rect','Rule',50,92,620,2,gold);
t('Headline','صمّم فكرتك',101,120,85);
t('Course','ورشة التصميم الجرافيكي',224,55,30,gold);
for(let j=0;j<9;j++)a('ellipse','Orbit '+j,110+j*24,310+j*12,370-j*4,370-j*4,['#ffab67','#ed5866','#bc234d','#651638','#2b1026'][j%5],{endColor:['#ae1644','#32102a','#de3458','#ec5260','#ffbe71'][j%5]});
t('Mark','Aa',442,246,170,white,'Georgia');
a('rect','CTA',200,765,320,72,gold);
t('Action','احجز مكانك',765,72,31,ink);
console.log(design({width:720,height:900,layers},false))
