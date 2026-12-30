import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fixtureRoutes} from '../../blood-port/font-routes.mjs';
const out=path.resolve(process.argv[2]);await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox']});
const result=[];
try{
for(const width of [1440,390])for(const [name,port]of [['astro',4321],['native',4322],['blood-web',4323]]){
 const c=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:'no-preference',locale:'en-US'});await fixtureRoutes(c);
 const p=await c.newPage();
 // CSS animations are paused immediately as they are discovered on each parser/render tick.
 await p.addInitScript(()=>{window.__recorded=[];const scan=()=>{for(const a of document.getAnimations()){if(!window.__recorded.includes(a)){a.pause();a.currentTime=0;window.__recorded.push(a)}}requestAnimationFrame(scan)};requestAnimationFrame(scan)});
 await p.goto('http://127.0.0.1:'+port+'/',{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(100);
 let count=await p.evaluate(()=>window.__recorded.length);const files=[];
 for(const t of [0,1000/60,2000/60,3000/60,4000/60,250,500,1000]){
  await p.evaluate(t=>{for(const a of window.__recorded){a.pause();a.currentTime=t}},t);
  const file=`css-home-${width}-${Math.round(t*1000)}-${name}.png`;await p.screenshot({path:path.join(out,file),animations:'allow'});files.push({t,file});
 }
 result.push({name,width,count,files});await c.close();
}
}finally{await browser.close();await fs.writeFile(path.join(out,'css-motion.json'),JSON.stringify(result,null,2))}
