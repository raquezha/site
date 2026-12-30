import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fixtureRoutes} from './font-routes.mjs';
// Discover the actual reference routes rather than hard-coding today's article list.
const referenceRoot=path.resolve(process.env.ASTRO_DIST??'dist');
async function htmlRoutes(dir,base=dir){
 const out=[];
 for(const entry of await fs.readdir(dir,{withFileTypes:true})){
  const full=path.join(dir,entry.name);
  if(entry.isDirectory())out.push(...await htmlRoutes(full,base));
  else if(entry.name.endsWith('.html')){
   const rel=path.relative(base,full).split(path.sep).join('/');
   const route=rel.endsWith('index.html')?'/'+rel.slice(0,-10):'/'+rel;
   out.push(route==='/writing/kitchen-sink/iframe/'?route+'#cpu-race':route);
  }
 }
 return out.sort();
}
const routes=await htmlRoutes(referenceRoot);
const out=process.argv[2]??'blood-port/evidence';
const origins=[process.env.ASTRO_URL??'http://127.0.0.1:4321',process.env.BLOOD_URL??'http://127.0.0.1:4322'];
await fs.mkdir(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
const records=[];
try {
 for (const width of [1440,390,320]) {
  const ctx=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:'reduce',locale:'en-US'});
  await fixtureRoutes(ctx);
  for(const route of routes) {
   const safe=route.replace(/[^a-z0-9]+/gi,'-').replace(/^-|-$/g,'')||'home';
   const slug=safe+'-'+createHash('sha256').update(route).digest('hex').slice(0,8);
   for(let i=0;i<2;i++){
    const page=await ctx.newPage(), errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const response=await page.goto(origins[i]+route,{waitUntil:'load',timeout:30000});
    await page.evaluate(async()=>{await document.fonts.ready;});
    await page.waitForTimeout(250);
    const metrics=await page.evaluate(()=>({title:document.title,bodyText:document.querySelector('main')?.innerText??'',headings:[...document.querySelectorAll('main h1,main h2,main h3')].map(x=>({text:x.textContent,id:x.id})),links:[...document.querySelectorAll('main a[href]')].map(x=>({text:x.textContent.trim(),href:x.getAttribute('href')})),scrollHeight:document.documentElement.scrollHeight,overflow:document.documentElement.scrollWidth>innerWidth,footnotes:document.querySelectorAll('[data-footnote-ref]').length,code:document.querySelectorAll('pre code').length,copy:document.querySelectorAll('.code-copy-btn').length,images:[...document.images].map(x=>({src:x.getAttribute('src'),loaded:x.complete&&x.naturalWidth>0})),fonts:[...document.fonts].map(x=>({family:x.family,status:x.status})),css:getComputedStyle(document.body).fontFamily}));
    const file=path.join(out,slug+'-'+width+'-'+(i?'blood':'astro')+'.png');
    await page.screenshot({path:file,animations:'disabled',fullPage:false});
    if(!route.includes('iframe') && metrics.scrollHeight>950) {
      await page.evaluate(()=>window.scrollTo(0,document.documentElement.scrollHeight));
      await page.waitForTimeout(200);
      await page.screenshot({path:file.replace('.png','-bottom.png'),animations:'disabled'});
    }
    if(width===1440){
      for(const selector of ['.post pre','.post .task-list-item','.post table']){
       const els=page.locator(selector); const n=await els.count();
       for(let j=0;j<n;j++){
        const el=els.nth(j);const rect=await el.boundingBox();
        if(rect&&rect.width>0&&rect.height>0&&rect.height<3000) {
         await el.screenshot({path:file.replace('.png','-component-'+selector.split(' ').at(-1).replace('.','')+'-'+j+'.png'),animations:'disabled'});
        }
       }
      }
    }
    records.push({route,width,variant:i?'blood':'astro',status:response?.status(),file,errors,...metrics});
    await page.close();
   }
  }
  await ctx.close();
 }
} finally {
 await browser.close();
 await fs.writeFile(path.join(out,'metrics.json'),JSON.stringify(records,null,2));
}
