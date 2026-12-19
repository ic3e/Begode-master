// node render.mjs [from] [to]   (serve this folder first: python3 -m http.server 8767 --bind 127.0.0.1)
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,,from='0',to='99']=process.argv;
const OUTD=process.env.OUTD||'stills'; fs.mkdirSync(OUTD,{recursive:true});
const W=+(process.env.W||2400), H=+(process.env.H||1500);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:W,height:H}});
p.on('console',m=>console.log('page:',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:8767/${process.env.PAGE||'stills.html'}?w=${W}&h=${H}&res=${process.env.RES||'8k'}`);
await p.waitForFunction('window.READY===true',null,{timeout:300000});
const n=await p.evaluate('window.NFRAMES'); const t0=Date.now();
for(let i=+from;i<Math.min(n,+to);i++){ await p.evaluate(i=>window.setFrame(i),i);
  await p.screenshot({path:`${OUTD}/f${String(i).padStart(2,'0')}.png`}); console.log('frame',i,((Date.now()-t0)/1000).toFixed(1)+'s'); }
await b.close();
