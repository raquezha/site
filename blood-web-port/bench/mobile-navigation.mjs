import {chromium,devices} from 'playwright';
import fs from 'node:fs/promises';
import {spawn} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));
const out=path.resolve(process.argv[2]);
await fs.mkdir(out,{recursive:true});
const port=4324, url='http://127.0.0.1:'+port;
const server=spawn('python',[path.join(dir,'serve-navigation.py'),String(port),path.resolve(process.argv[3]??'web-dist'),path.resolve('blood-port/font-fixture'),path.join(out,'navigation-requests.jsonl')],{stdio:'inherit'});
const records=[];
let browser;
function median(xs){return [...xs].sort((a,b)=>a-b)[Math.floor(xs.length/2)]}
async function tap(page,route){
 const start=Date.now();
 await Promise.all([page.waitForURL(url+route,{waitUntil:'commit'}),page.locator('section[aria-labelledby="section-writing"] a[href="'+route+'"]').click()]);
 await page.waitForFunction(()=>performance.getEntriesByName('first-contentful-paint').length>0);
 await page.waitForLoadState('load');
 return page.evaluate(start=>{
  const n=performance.getEntriesByType('navigation')[0],p=performance.getEntriesByName('first-contentful-paint')[0];
  const r=performance.getEntriesByType('resource');
  return {tapFCP:Math.round(performance.timeOrigin+p.startTime-start),transfer:n.transferSize,encoded:n.encodedBodySize,redirects:n.redirectCount,resources:r.length,
    scriptRequests:r.filter(x=>x.initiatorType==='script').map(x=>x.name),
    transition:document.documentElement.classList.contains('is-view-transition')};
 },start);
}
try{
 for(let i=0;i<40;i++){try{if((await fetch(url)).ok)break;}catch{} await new Promise(r=>setTimeout(r,100));}
 browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox']});
 const routes=['/writing/figma-with-ai-agents/','/writing/self-hosting-penpot/'];
 for(let i=0;i<3;i++)for(const route of routes){
  const context=await browser.newContext({...devices['Pixel 7'],viewport:{width:390,height:844},deviceScaleFactor:1});
  try{
   const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
   const cdp=await context.newCDPSession(page);await cdp.send('Network.enable');await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:250*1024,uploadThroughput:90*1024,connectionType:'cellular4g'});
   await page.goto(url,{waitUntil:'load'});
   const cold=await tap(page,route);
   await page.goBack({waitUntil:'load'});
   await page.waitForURL(url+'/');
   const warm=await tap(page,route);
   records.push({route,cold,warm,errors});console.log(JSON.stringify(records.at(-1)));
  }finally{await context.close()}
 }
 const summary=routes.map(route=>({route,cold:median(records.filter(x=>x.route===route).map(x=>x.cold.tapFCP)),warm:median(records.filter(x=>x.route===route).map(x=>x.warm.tapFCP))}));
 await fs.writeFile(path.join(out,'navigation-results.json'),JSON.stringify({records,summary},null,2));
 const limits=JSON.parse(await fs.readFile(path.join(dir,'navigation-budget.json'),'utf8'));
 for(const {route,cold,warm,errors} of records){
  const max=limits[route];
  if(!max||errors.length||[cold,warm].some(x=>x.redirects!==0||x.scriptRequests.length||!x.transition||x.encoded>max.doc||x.resources>max.resources)||warm.transfer!==0)
   throw Error('Mobile navigation structure/budget regression: '+JSON.stringify({route,cold,warm,errors}));
 }
 for(const s of summary){
  const max=limits[s.route];
  if(s.cold>max.cold_ms||s.warm>max.warm_ms)throw Error('Mobile navigation median regression '+JSON.stringify(s));
 }
}finally{await browser?.close();server.kill();await fs.writeFile(path.join(out,'navigation-partial.json'),JSON.stringify(records,null,2))}
