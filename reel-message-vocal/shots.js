const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const out=process.env.SHOTS_DIR||path.join(__dirname,'shots');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.join(__dirname,'montage.html'));await p.waitForTimeout(300);await p.evaluate(()=>window.READY);
for(const t of process.argv.slice(2).map(Number)){await p.evaluate(t=>T(t),t);await p.screenshot({path:path.join(out,`t${t}.png`)});}
await b.close();})();
