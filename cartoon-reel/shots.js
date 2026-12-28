const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto('file://'+require('path').join(__dirname,'index.html'));await p.waitForTimeout(300);
require('fs').mkdirSync(process.env.SHOTS_DIR||require('path').join(__dirname,'shots'),{recursive:true});const ts=process.argv.slice(2).map(Number);
for(const t of ts){await p.evaluate(t=>T(t),t);await p.screenshot({path:`${process.env.SHOTS_DIR||require('path').join(__dirname,'shots')}/t${t}.png`,scale:'css'});}
await b.close();})();
