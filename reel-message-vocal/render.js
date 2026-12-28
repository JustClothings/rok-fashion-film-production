// Renders montage.html frame by frame at 24 fps into video.mp4 (no sound).
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto('file://'+path.join(__dirname,'montage.html'));await p.waitForTimeout(300);await p.evaluate(()=>window.READY);
const [D,FPS]=await p.evaluate(()=>[window.DURATION,window.FPS]);const N=Math.round(D*FPS);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',path.join(__dirname,'video.mp4')]);
for(let i=0;i<N;i++){await p.evaluate(t=>T(t),i/FPS);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('frames',N);})();
