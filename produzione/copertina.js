// uso: node copertina.js NN "Titolo" "Messaggio nel fumetto"  -> ../copertine/epNN.jpg
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,n,titolo,msg]=process.argv,esc=x=>x.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const logo=fs.readFileSync(path.join(__dirname,'../grafica/profilo.svg'),'utf8').replace(/<rect[^>]*\/>/,'');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:radial-gradient(circle at 50% 42%,#34141c,#0d0a10 58%,#050609);font-family:Inter;color:#f6e9dc;position:relative}
#c{position:absolute;top:290px;bottom:290px;left:90px;right:90px;display:flex;flex-direction:column;justify-content:center}
.l{width:430px;height:430px;margin:0 auto 10px}.l svg{width:100%;height:100%}
h1{font-size:150px;line-height:1.02;font-weight:800;letter-spacing:-5px;text-align:center;text-wrap:balance}
.m{align-self:center;max-width:860px;margin-top:64px;background:#242c39;color:#f0f2f5;border-radius:50px;border-bottom-left-radius:12px;padding:38px 50px;font-size:60px;line-height:1.25;font-weight:500;text-wrap:balance}
.t{align-self:center;margin-top:52px;font-size:58px;font-weight:700;color:#ff6b6b;font-variant-numeric:tabular-nums}</style>
<div id=c><div class=l>${logo}</div><h1>${esc(titolo)}</h1><div class=m>${esc(msg)}</div><div class=t>02:47</div></div>`);
await p.evaluate(()=>{const h=document.querySelector('h1'),c=document.querySelector('#c');let s=150;while((h.scrollWidth>c.clientWidth||c.scrollHeight>c.clientHeight)&&s>70)h.style.fontSize=(s-=5)+'px';return document.fonts.ready});
await p.screenshot({path:path.join(__dirname,`../copertine/ep${n}.jpg`),type:'jpeg',quality:93});await b.close()})()
