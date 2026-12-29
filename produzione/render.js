const {chromium}=require('playwright'),fs=require('fs'),{spawnSync}=require('child_process');
(async()=>{const id=process.argv[2],only=process.argv[3],ep=JSON.parse(fs.readFileSync(id+'.json')),F=30,N=ep.dur*F;
const dir=process.env.FR;fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch();
const list=only?only.split(',').map(x=>Math.round(x*F)):[...Array(N).keys()];
await Promise.all([0,1,2,3].map(async w=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/scene.html');await p.evaluate(d=>{init(d);return document.fonts.ready},ep);
const n=Math.ceil(list.length/4);let last,prev;
for(let i=w*n;i<Math.min(list.length,(w+1)*n);i++){const h=await p.evaluate(t=>{render(t);return document.body.innerHTML+document.body.style.cssText},list[i]/F);const f=`${dir}/${String(list[i]).padStart(5,'0')}.jpg`;
if(h===last)fs.copyFileSync(prev,f);else await p.screenshot({path:f,type:'jpeg',quality:94});last=h;prev=f}}));await b.close()})()
