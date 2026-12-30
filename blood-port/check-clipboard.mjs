import {chromium} from 'playwright';
import {fixtureRoutes} from './font-routes.mjs';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM??'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
const ctx=await browser.newContext({permissions:['clipboard-read','clipboard-write'],reducedMotion:'reduce'});
await fixtureRoutes(ctx);
const origin=[process.env.ASTRO_URL??'http://127.0.0.1:4321',process.env.BLOOD_URL??'http://127.0.0.1:4322'];
const results=[];
try{
 for(const slug of ['figma-to-code','kitchen-sink','no-capture','self-hosting-outline','self-hosting-penpot']){
  const pairs=[];
  for(const url of origin){
   const p=await ctx.newPage();await p.goto(url+'/writing/'+slug+'/');const blocks=p.locator('.post pre');const contents=[];
   for(let i=0;i<await blocks.count();i++){
    const block=blocks.nth(i);const expected=await block.locator('code').innerText();await block.locator('.code-copy-btn').click();
    const actual=await p.evaluate(()=>navigator.clipboard.readText());
    if(actual!==expected) throw new Error('clipboard differs from rendered code '+slug+' '+i);
    contents.push(actual);
   }
   pairs.push(contents);await p.close();
  }
  if(JSON.stringify(pairs[0])!==JSON.stringify(pairs[1]))throw new Error('Astro/Blood clipboard differs '+slug);
  results.push({slug,blocks:pairs[0].length,identical:true});
 }
 console.log(JSON.stringify(results,null,2));
}finally{await browser.close()}
