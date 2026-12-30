// Focused local authoring checks; existing release fixtures retain their original API.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
import { fixtureRoutes } from '../blood-port/font-routes.mjs';
import { createServer } from 'node:http';
import { readFile, mkdir, stat } from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

const [slug,componentJson,fixtureJson]=process.argv.slice(2);
const components=JSON.parse(componentJson), fixtures=JSON.parse(fixtureJson);
const root=process.cwd(), output=path.join(root,'author-evidence');
await mkdir(output);
const routes=['/writing/'+slug+'/',...(components.length?['/writing/kitchen-sink/']:[])];
const mime={'.html':'text/html; charset=utf-8','.js':'application/javascript','.mjs':'application/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.woff2':'font/woff2','.mp4':'video/mp4','.webm':'video/webm','.xml':'application/xml'};
async function serve(dir){
  const base=path.join(root,dir);
  const s=createServer(async(req,res)=>{
    try{
      const rel=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
      let f=path.resolve(base,'.'+rel);
      if(!(f.startsWith(base+path.sep)||f===base))throw Error('Outside preview');
      if((await stat(f)).isDirectory())f=path.join(f,'index.html');
      const body=await readFile(f);
      res.writeHead(200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream','Cache-Control':'no-store','X-Robots-Tag':'noindex, nofollow'});res.end(body);
    }catch{res.writeHead(404);res.end();}
  });
  await new Promise(resolve=>s.listen(0,'127.0.0.1',resolve));
  return {server:s,url:'http://127.0.0.1:'+s.address().port};
}
const tests=[];
for(const spec of fixtures){
  const m=spec.match(/^((?:tests|blood-port|blood-web-port)\/[a-zA-Z0-9_./-]+\.mjs)#([a-zA-Z_$][a-zA-Z0-9_$]*)$/);
  assert(m&&!m[1].split('/').includes('..'),'Fixture must be an explicitly tracked repository module and named export');
  // The snapshot contains only Git-tracked files.
  const f=(await import(pathToFileURL(path.resolve(root,m[1]))))[m[2]];
  assert(typeof f==='function','Fixture export missing');tests.push(f);
}
const engines=[['astro',await serve('dist')],['blood-web',await serve('web-dist')]];
let browser;
try{
 browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox']});
 for(const width of [1440,390,320]){
  for(const [name,{url}] of engines){
   const c=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:'reduce',locale:'en-US'});
   // All loaded draft content stays local. Existing font fixtures terminate
   // Google/Cloudflare requests locally; other external requests are blocked.
   const blocked=[];
   await c.route('**/*',r=>{if(r.request().url().startsWith(url+'/'))return r.continue();blocked.push(r.request().url());return r.abort();});
   await fixtureRoutes(c);
   const p=await c.newPage(), errors=[],missing=[];
   p.on('pageerror',e=>errors.push(e.message));
   p.on('response',r=>{if(r.url().startsWith(url+'/')&&r.status()>=400)missing.push(r.url());});
   for(const route of routes){
    const response=await p.goto(url+route,{waitUntil:'load'});assert.equal(response.status(),200);
    await p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(async i=>{i.loading='eager';await i.decode()}))});
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,'Page overflow: '+route);
    for(const id of components){const item=p.locator('[id='+JSON.stringify(id)+']');assert.equal(await item.count(),1,'Missing or duplicate reusable component '+id);assert(await item.isVisible());}
    await p.screenshot({path:path.join(output,route.replaceAll('/','_')+width+'-'+name+'.png'),animations:'disabled',fullPage:true});
   }
   for(const f of tests){await p.emulateMedia({reducedMotion:'reduce'});await p.goto(url+routes[0]);await f(p,width,name,output,url);}
   assert.deepEqual(errors,[],'Browser errors');assert.deepEqual(missing,[],'Missing local browser asset');
   assert.deepEqual(blocked,[],'Unpinned external resource blocked from private preview');
   await c.close();
  }
 }
 // Same pixel threshold as release comparator. Scope to selected routes only.
 const code=String.raw`from pathlib import Path
from PIL import Image,ImageChops
for a in sorted(Path('author-evidence').glob('*-astro.png')):
 b=Path(str(a).replace('-astro.png','-blood-web.png'))
 x,y=Image.open(a).convert('RGB'),Image.open(b).convert('RGB')
 assert x.size==y.size,('Screenshot geometry mismatch',a.name,x.size,y.size)
 r,g,v=ImageChops.difference(x,y).split()
 m=ImageChops.lighter(ImageChops.lighter(r,g),v)
 delta=100*sum(m.histogram()[9:])/(x.width*x.height)
 assert delta<=2,('Screenshot color mismatch',a.name,delta)
 print(a.name,round(delta,5),'% difference')`;
 const pixels=spawnSync('python3',['-c',code],{stdio:'inherit'});assert.equal(pixels.status,0);
 console.log('Scoped visual and deterministic fixture checks passed.');
}finally{
 if(browser)await browser.close();
 for(const [,e]of engines)e.server.close();
}
