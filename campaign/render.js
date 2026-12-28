// node campaign/render.js  → campaign/out/<id>-feed.png (1080x1350) and <id>-story.png (1080x1920)
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const dir=__dirname;const list=JSON.parse(fs.readFileSync(path.join(dir,'visuals.json')));
fs.mkdirSync(path.join(dir,'out'),{recursive:true});const b=await chromium.launch();
for(const v of list){if(!fs.existsSync(path.join(dir,v.img))){console.log('skip (no photo yet):',v.id);continue}
 for(const [fmt,h] of [['feed',1350],['story',1920]]){const p=await b.newPage({viewport:{width:1080,height:h}});
  const u='file://'+path.join(dir,'layout.html')+'?'+new URLSearchParams({fmt,img:'file://'+path.join(dir,v.img),time:v.time,line:v.line});
  await p.goto(u);await p.waitForTimeout(400);await p.screenshot({path:path.join(dir,'out',`${v.id}-${fmt}.png`)});await p.close();
  console.log('ok',v.id,fmt)}}
await b.close()})();
