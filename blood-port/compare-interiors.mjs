import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fixtureRoutes} from './font-routes.mjs';
const referenceRoot=path.resolve(process.env.ASTRO_DIST??'dist','writing');
const routes=(await fs.readdir(referenceRoot,{withFileTypes:true})).filter(x=>x.isDirectory()).map(x=>x.name).sort();
const candidates=[];
for(const slug of routes){try{await fs.access(path.join(referenceRoot,slug,'index.html'));candidates.push(slug)}catch{}}

const scenes=['cpu-race','memory-pulse','cold-build','concurrency','data-race'];
const root=process.argv[2]??'blood-port/extended-evidence';
const origins=[process.env.ASTRO_URL??'http://127.0.0.1:4321',process.env.BLOOD_URL??'http://127.0.0.1:4322'];
await fs.mkdir(root,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
const results=[];
try{
 for(const width of [1440,390,320]){
  const ctx=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:'reduce',locale:'en-US'});
  await fixtureRoutes(ctx);
  for(const slug of width===320?candidates.filter(x=>x==='kitchen-sink'):candidates){
   for(let i=0;i<2;i++){
    const p=await ctx.newPage(), variant=i?'blood':'astro',errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(origins[i]+'/writing/'+slug+'/',{waitUntil:'load'});
    await p.evaluate(async()=>{await document.fonts.ready;for(const el of document.querySelectorAll('img,iframe,video')){el.loading='eager';}
     for(const v of document.querySelectorAll('video')){v.pause();v.removeAttribute('autoplay');if(v.readyState>0)v.currentTime=0;}
    });
    const steps=await p.evaluate(()=>Math.ceil(document.documentElement.scrollHeight/700));
    for(let j=0;j<steps;j++){await p.evaluate(y=>window.scrollTo(0,y),j*700);await p.waitForTimeout(35);}
    await p.evaluate(async()=>{await Promise.allSettled([...document.images].map(x=>x.decode()));window.scrollTo(0,0);for(const v of document.querySelectorAll('video')){v.pause();if(v.readyState>0)v.currentTime=0;}});
    await p.waitForTimeout(350);
    const health=await p.evaluate(()=>({height:document.documentElement.scrollHeight,missingImages:[...document.images].filter(x=>!x.complete||!x.naturalWidth).map(x=>x.getAttribute('src')),videos:[...document.querySelectorAll('video')].map(x=>({ready:x.readyState,width:x.videoWidth,height:x.videoHeight,error:x.error?.message??null})),frames:[...document.querySelectorAll('iframe.scene-iframe')].map(x=>({src:x.getAttribute('src'),height:Math.round(x.getBoundingClientRect().height),svg:!!x.contentDocument?.querySelector('svg')})),overflow:document.documentElement.scrollWidth>innerWidth}));
    await p.screenshot({path:path.join(root,`${slug}-${width}-${variant}-full.png`),fullPage:true,animations:'disabled'});
    let widget=null;
    if(slug==='kitchen-sink'){
     const box=p.locator('.ks-widget'),btn=p.locator('.ks-toggle');
     await box.scrollIntoViewIfNeeded();
     await box.screenshot({path:path.join(root,`widget-${width}-${variant}-on.png`),animations:'disabled'});
     await btn.click();await p.mouse.move(0,0);
     widget={state:await box.getAttribute('data-state'),pressed:await btn.getAttribute('aria-pressed'),text:await p.locator('.ks-chip').textContent()};
     await box.screenshot({path:path.join(root,`widget-${width}-${variant}-off.png`),animations:'disabled'});
    }
    results.push({slug,width,variant,errors,health,widget});
    await p.close();
   }
  }
  if(width!==320){
   for(const scene of scenes)for(let i=0;i<2;i++){
    const p=await ctx.newPage(),variant=i?'blood':'astro',errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(origins[i]+'/writing/kitchen-sink/iframe/#'+scene,{waitUntil:'load'});
    await p.locator('#app svg').waitFor({timeout:10000});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
    const svg=p.locator('#app svg');await svg.screenshot({path:path.join(root,`scene-${scene}-${width}-${variant}.png`),animations:'disabled'});
    results.push({scene,width,variant,errors,svg:true});await p.close();
   }
  }
  await ctx.close();
 }
}finally{
 await browser.close();
 await fs.writeFile(path.join(root,'interiors-metrics.json'),JSON.stringify(results,null,2));
}
