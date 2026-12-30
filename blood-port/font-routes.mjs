import path from 'node:path';
import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
const dir=fileURLToPath(new URL('./font-fixture/',import.meta.url));
export async function fixtureRoutes(context){
 await context.route('https://fonts.googleapis.com/css2?**',async r=>r.fulfill({contentType:'text/css',body:await fs.readFile(path.join(dir,'inter.css'),'utf8')}));
 await context.route('https://fonts.gstatic.com/s/inter/**',async r=>{
  const file=new URL(r.request().url()).pathname.split('/').at(-1);
  await r.fulfill({contentType:'font/woff2',body:await fs.readFile(path.join(dir,file)),headers:{'access-control-allow-origin':'*'}});
 });
 await context.route('https://static.cloudflareinsights.com/**',r=>r.fulfill({contentType:'application/javascript',body:''}));
}
