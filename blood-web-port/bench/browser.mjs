import {chromium} from 'playwright';
import {waitForSceneReadiness} from './scene-readiness.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {fixtureRoutes} from '../../blood-port/font-routes.mjs';
import {articleFramePaths,verifyArticleFrames} from './article-frames.mjs';
import {verifyComposeArticle} from './compose-article.mjs';
const out=path.resolve(process.argv[2]??'three-way-browser');
await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox']});
const variants=[['astro','http://127.0.0.1:4321'],['native','http://127.0.0.1:4322'],['blood-web','http://127.0.0.1:4323']];
const published=(await fs.readdir('dist/writing',{withFileTypes:true})).filter(x=>x.isDirectory()).map(x=>x.name);
const videoRoutes=[], sceneSet=new Set(), articleScenes=new Set();
for(const slug of published){
 const data=await fs.readFile(path.join('dist/writing',slug,'index.html'),'utf8');
 if(/<video\b/i.test(data))videoRoutes.push(slug);
 for(const match of data.matchAll(/<iframe\b[^>]*\bsrc="([^"]+)"/gi)){
  const src=match[1];
  if(/^\/writing\/kitchen-sink\/iframe\/?#/.test(src))sceneSet.add(src.split('#')[1]);
  else if(slug==='exploring-blood' && articleFramePaths.has(src)) articleScenes.add(src);
  else throw Error('New iframe requires a deterministic test fixture: '+src);
 }
}
const scenes=[...sceneSet].sort();
if(articleScenes.size && articleScenes.size!==articleFramePaths.size)throw Error('Incomplete Blood article iframe coverage');
const frameCache=new Map;
function frameTimes(src){
 const u=new URL(src);if(u.hostname!=='127.0.0.1')throw Error('Remote video needs a pinned fixture: '+src);
 const file=path.resolve('public',decodeURIComponent(u.pathname).replace(/^\//,''));
 if(!file.startsWith(path.resolve('public')+path.sep))throw Error('Unsafe video path');
 if(!frameCache.has(file)){
  const probe=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','json',file],{encoding:'utf8',maxBuffer:20*1024*1024}));
  const times=probe.frames.map(x=>Number(x.best_effort_timestamp_time));if(!times.length||times.some(x=>!Number.isFinite(x)))throw Error('Missing video timestamps: '+file);frameCache.set(file,times);
 }return frameCache.get(file);
}
const records={videos:[],scenes:[],loads:[],pages:[],articleFrames:[],composeArticle:[]};
const pagesOnly=process.argv.includes('--pages-only');
const mediaOnly=process.argv.includes('--media-only');
const loadsOnly=process.argv.includes('--loads-only');
const skipLoads=process.argv.includes('--skip-loads');
if ((loadsOnly && skipLoads) || ((loadsOnly || skipLoads) && (pagesOnly || mediaOnly))) throw Error('Incompatible browser modes');
const save=async()=>fs.writeFile(path.join(out,'browser-results.json'),JSON.stringify(records,null,2));
const hash=b=>createHash('sha256').update(b).digest('hex');
async function context(width=1440,motion='reduce'){
 const ctx=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:motion,locale:'en-US'});
 await fixtureRoutes(ctx);return ctx;
}
try {
 // Interleaved browser load trials; fresh contexts; local network and pinned fonts.
 if (!pagesOnly&&!mediaOnly&&!skipLoads) for (let i=0;i<8;i++) for (const route of ['/','/writing/kitchen-sink/']) for(let j=0;j<3;j++){
   const [name,url]=variants[(i+j)%3];const c=await context();const p=await c.newPage();
   await p.addInitScript(()=>{window.__lcp=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true})});
   const errors=[];p.on('pageerror',e=>errors.push(e.message));
   await p.goto(url+route,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
   const m=await p.evaluate(()=>{const n=performance.getEntriesByType('navigation')[0],paint=performance.getEntriesByType('paint');return {ttfb_ms:n.responseStart-n.startTime,dom_content_loaded_ms:n.domContentLoadedEventEnd,load_ms:n.loadEventEnd,fcp_ms:paint.find(x=>x.name==='first-contentful-paint')?.startTime??null,lcp_ms:window.__lcp||null,html_transfer_bytes:n.transferSize,resource_count:performance.getEntriesByType('resource').length,resource_transfer_bytes:performance.getEntriesByType('resource').reduce((s,x)=>s+x.transferSize,0),script_resources:performance.getEntriesByType('resource').filter(x=>x.initiatorType==='script').map(x=>({url:x.name,bytes:x.encodedBodySize})),inline_script_bytes:[...document.scripts].filter(s=>!s.src).reduce((s,x)=>s+new TextEncoder().encode(x.textContent).length,0)}});
   records.loads.push({name,route,repetition:i,errors,...m});await c.close();
 }
 await save();
 if (!loadsOnly) {
 // Whole-site screenshots and browser structure at desktop/mobile/small mobile, not only current posts.
 const routes=['/','/404.html',...(await fs.readdir('dist/writing',{withFileTypes:true})).filter(x=>x.isDirectory()).map(x=>'/writing/'+x.name+'/'),'/writing/kitchen-sink/iframe/#cpu-race'];
 if(!mediaOnly) for(const width of [1440,390,320]) for(const route of routes) for(const [name,url] of variants){
   const c=await context(width);const p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));
   const resp=await p.goto(url+route,{waitUntil:'load'});await p.evaluate(async()=>{await document.fonts.ready;for(const img of document.images)img.loading='eager';await Promise.allSettled([...document.images].map(i=>i.decode()));});await waitForSceneReadiness(p);await p.waitForTimeout(200);
   const m=await p.evaluate(()=>({height:document.documentElement.scrollHeight,overflow:document.documentElement.scrollWidth>innerWidth,title:document.title,headings:[...document.querySelectorAll('main h1,main h2,main h3')].map(x=>[x.textContent,x.id]),links:[...document.querySelectorAll('main a[href]')].map(x=>[x.textContent.trim(),x.getAttribute('href')]),images:[...document.images].map(x=>[x.getAttribute('src'),x.complete&&x.naturalWidth>0]),inter:[...document.fonts].some(x=>x.family==='Inter'&&x.status==='loaded')}));
   if(route==='/'){
     const footer=await p.evaluate(()=>{const f=document.querySelector('.footer'),c=[...f.children].map(n=>n.getBoundingClientRect());return {count:c.length,location:f.querySelector(".footer-location").innerText.trim(),centers:c.map(r=>(r.top+r.bottom)/2),width:f.scrollWidth,available:f.clientWidth}})
     if(footer.location!==(width>=480?"Based in the Philippines with eight cats.":"Philippines · 8 cats") || footer.count!==3 || Math.max(...footer.centers)-Math.min(...footer.centers)>2 || footer.width>footer.available+1)throw Error('Homepage footer must remain one aligned line: '+JSON.stringify({name,width,footer}))
   }
   if(route==='/writing/kitchen-sink/' && width===1440){
     m.layoutDiagnostics=await p.evaluate(()=>({
       height:document.documentElement.scrollHeight,
       frames:[...document.querySelectorAll('iframe')].map(f=>({src:f.getAttribute('src'),loading:f.loading,rect:f.getBoundingClientRect().toJSON(),inlineHeight:f.style.height,documentReady:f.contentDocument?.readyState??null,documentHeight:f.contentDocument?.documentElement?.scrollHeight??null,svg:!!f.contentDocument?.querySelector('svg')})),
       videos:[...document.querySelectorAll('video')].map(v=>({src:v.currentSrc,ready:v.readyState,width:v.videoWidth,height:v.videoHeight,rect:v.getBoundingClientRect().toJSON()})),
       figures:[...document.querySelectorAll('main figure')].map(f=>({rect:f.getBoundingClientRect().toJSON(),html:f.outerHTML.slice(0,300)}))
     }));
   }
   const file='page-'+Buffer.from(route,'utf8').toString('hex')+'-'+width+'-'+name+'.png';
   await p.screenshot({path:path.join(out,file),animations:'disabled'});
   records.pages.push({name,route,width,status:resp.status(),file,errors,...m});
   if(route==='/writing/kitchen-sink/' && width===1440) await p.screenshot({path:path.join(out,'diagnostic-full-'+name+'.png'),fullPage:true,animations:'disabled'});
   await c.close();
 }
 await save();
 if (!pagesOnly) for(const width of [1440,390])for (const slug of videoRoutes)for(const [name,url] of variants){
   const c=await context(width);const p=await c.newPage();await p.goto(url+'/writing/'+slug+'/',{waitUntil:'load'});
   const vs=p.locator('video');for(let idx=0;idx<await vs.count();idx++){
    const v=vs.nth(idx);await v.scrollIntoViewIfNeeded();
    try{
      const info=await v.evaluate(async v=>{v.pause();v.removeAttribute('autoplay');v.preload='auto';if(v.readyState<2){await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('decode timeout')),15000);v.addEventListener('loadeddata',()=>{clearTimeout(timer);resolve()},{once:true});v.addEventListener('error',()=>{clearTimeout(timer);reject(Error(v.error?.message))},{once:true});v.load()})}return {src:v.currentSrc.split('/').at(-1),sourceURL:v.currentSrc,duration:v.duration,videoWidth:v.videoWidth,videoHeight:v.videoHeight,muted:v.muted,controls:v.controls,loop:v.loop}});
      const pts=frameTimes(info.sourceURL);const frames=[0,1,2,3,4,60,Math.floor(pts.length/2),pts.length-2].filter(n=>n>=0&&n<pts.length);
      const samples=[];
      for(const n of [...new Set(frames)]){
        const t=pts[n]+Math.max(0,((pts[n+1]??pts[n]+.0167)-pts[n])*.2);
        const x=await v.evaluate(async(v,t)=>{v.pause();if(Math.abs(v.currentTime-t)>1e-4){await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('seek timeout '+t)),12000);v.addEventListener('seeked',()=>{clearTimeout(timer);resolve()},{once:true});v.currentTime=t})}const canvas=document.createElement('canvas');canvas.width=v.videoWidth;canvas.height=v.videoHeight;canvas.getContext('2d').drawImage(v,0,0);return{requested:t,currentTime:v.currentTime,ready:v.readyState,image:canvas.toDataURL('image/png').split(',')[1]}},t);
        const img=Buffer.from(x.image,'base64');const file=`video-${slug}-${idx}-${width}-f${n}-${name}.png`;await fs.writeFile(path.join(out,file),img);
        samples.push({frame:n,requested:x.requested,currentTime:x.currentTime,ready:x.ready,sha256:hash(img),file});
      }
      const playback=await v.evaluate(async v=>{v.currentTime=0;v.muted=true;await v.play();const begin=v.currentTime;await new Promise(r=>setTimeout(r,400));const end=v.currentTime;v.pause();return {begin,end,advanced:end>begin+.1,paused:v.paused,error:v.error?.message??null}});
      records.videos.push({name,slug,idx,width,...info,samples,playback});
    }catch(e){records.videos.push({name,slug,idx,width,error:String(e)})}
    await save();
   }
   await c.close();
 }
 if(!pagesOnly && articleScenes.size)for(const width of [1440,390,320])for(const [name,url] of variants){
  const c=await context(width),p=await c.newPage();
  await p.goto(url+'/writing/exploring-blood/',{waitUntil:'load'});
  records.articleFrames.push(...await verifyArticleFrames(p,width,name,out));
  await c.close();await save();
 }
 if(!pagesOnly && published.includes('zero-boilerplate-svg-icons'))for(const width of [1440,768,390,320])for(const [name,url] of variants){
  const c=await context(width),p=await c.newPage();
  try{records.composeArticle.push(await verifyComposeArticle(p,width,name,out,url));}
  finally{await c.close();await save();}
 }
 // Deterministic RAF timeline: real DOM and IntersectionObserver, explicit 60Hz callbacks; compare frame 0–4 and later steps.
 if (!pagesOnly) for(const width of [1440,390])for(const scene of scenes)for(const [name,url] of variants){
  const c=await context(width,'no-preference');const p=await c.newPage();
  await p.addInitScript(()=>{let n=0,q=new Map;window.requestAnimationFrame=f=>{q.set(++n,f);return n};window.cancelAnimationFrame=id=>q.delete(id);window.__step=t=>{const x=[...q.values()];q.clear();for(const f of x)f(t);return x.length};window.__queued=()=>q.size});
  try{
   await p.goto(url+'/writing/kitchen-sink/iframe/#'+scene,{waitUntil:'load'});const svg=p.locator('#app svg');await svg.waitFor();await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
   const samples=[];let callbacks=0;
   const points=new Set([0,1,2,3,4,60,120,180,360]);
   for(let n=0;n<=360;n++){
    callbacks+=await p.evaluate(n=>window.__step(n*1000/60),n);
    if(points.has(n)){
     const file=`scene-${scene}-${width}-f${n}-${name}.png`;await svg.screenshot({path:path.join(out,file),animations:'allow'});
     samples.push({frame:n,sha256:hash(await fs.readFile(path.join(out,file))),file});
    }
   }
   records.scenes.push({name,scene,width,samples,callbacks,distinctFrames:new Set(samples.map(x=>x.sha256)).size});
  }catch(e){records.scenes.push({name,scene,width,error:String(e)})}
  await c.close();await save();
 }
 }
}finally{await browser.close();await save()}
