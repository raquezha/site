import assert from 'node:assert/strict';
export async function verifyComposeArticle(page, width, name, out, url) {
  const route='/writing/zero-boilerplate-svg-icons/';
  await page.goto(url+route,{waitUntil:'load'});
  await page.evaluate(()=>document.fonts.ready);
  const article = await page.locator('#svg-studio-window').evaluate(e=>{
    const code=e.querySelector('pre[data-language="xml"] code');
    const svg=e.querySelector('.svgstudio-board svg');
    return {markup:e.innerHTML.replace(/<button[^>]*class="code-copy-btn"[\s\S]*?<\/button>/g,''),
      valid:code.textContent.includes('d="'+svg.querySelector('path').getAttribute('d')+'"'),
      fill:svg.querySelector('path').getAttribute('fill'), lines:code.querySelectorAll('.line').length,
      counter:getComputedStyle(code.querySelector('.line'),'::before').content,
      copy:!!e.querySelector('.code-copy-btn'),overflow:document.documentElement.scrollWidth>innerWidth};
  });
  assert.ok(article.valid && article.fill==='#000000' && article.lines===6 && article.counter==='counter(line)' && article.copy && !article.overflow,JSON.stringify(article));
  const hero=page.locator('#svg-icon-flow');
  const fit=async()=>hero.evaluate(e=>{
    const strip=e.querySelector('.svgpack-strip'),svg=strip.querySelector('svg');
    const r=strip.getBoundingClientRect(),v=svg.getBoundingClientRect();
    const cards=[1,2,3,4].map((_,i)=>svg.querySelector('#flow-stage-'+['one','two','three','four'][i]).getBoundingClientRect());
    const mobile=e.dataset.grid==='true', labels=e.querySelector('.svgpack-labels');
    const labelSize=Number(labels.getAttribute('font-size'))*svg.getBoundingClientRect().width/svg.viewBox.baseVal.width;
    return {fits:strip.scrollWidth<=strip.clientWidth+1 && v.left>=r.left-1 && v.right<=r.right+1 && cards.every(c=>c.left>=r.left-1&&c.right<=r.right+1&&c.top>=r.top-1&&c.bottom<=r.bottom+1),
      allVisible:cards.every(c=>c.width>0&&c.height>0), labelCount:labels.children.length,
      readable:labelSize>=10, pageOverflow:document.documentElement.scrollWidth>innerWidth,
      clockwise:mobile?cards[0].left<cards[1].left&&cards[2].left>cards[3].left&&cards[0].top<cards[3].top&&cards[1].top<cards[2].top:cards.every((c,i)=>i===0||c.left>cards[i-1].left),
      returnArrow:getComputedStyle(e.querySelector('.svgpack-loop-return')).display!=='none'};
  });
  const verifyFit=async()=>{const f=await fit();assert.deepEqual(f,{fits:true,allVisible:true,labelCount:4,readable:true,pageOverflow:false,clockwise:true,returnArrow:width<=600});};
  await verifyFit();
  const reduced=await hero.evaluate(e=>({animations:e.getAnimations({subtree:true}).length,pop:getComputedStyle(e.querySelector('#flow-new-icon')).opacity,complete:getComputedStyle(e.querySelector('#flow-complete')).opacity}));
  assert.deepEqual(reduced,{animations:0,pop:'1',complete:'1'});
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.reload({waitUntil:'load'});
  const states=[];
  for(const [label,fraction] of [['drop',.15],['sync',.38],['pop',.63],['suggestion',.86],['complete',.94]]){
    const state=await hero.evaluate((e,fraction)=>{
      const anim=e.getAnimations({subtree:true}).filter(a=>a.effect?.target?.hasAttribute('data-motion'));
      anim.forEach(a=>{a.pause();a.currentTime=Number(a.effect.getTiming().duration)*fraction;});
      const get=id=>getComputedStyle(e.querySelector('#'+id));
      return {animations:anim.length, duration:anim[0]?.effect.getTiming().duration, drop:get('flow-file').transform,sync:get('flow-sync').transform,pop:Number(get('flow-new-icon').opacity),suggestion:Number(get('flow-suggestion').opacity),complete:Number(get('flow-complete').opacity)};
    },fraction);
    assert.equal(state.animations,width<=600?15:14);
    assert.equal(state.duration,3120);
    if(label==='drop')assert.notEqual(state.drop,'matrix(1, 0, 0, 1, 0, 17)');
    if(label==='sync')assert.notEqual(state.sync,'matrix(1, 0, 0, 1, 0, 0)');
    if(label==='pop')assert.equal(state.pop,1);
    if(label==='suggestion')assert.equal(state.suggestion,1);
    if(label==='complete')assert.equal(state.complete,1);
    await verifyFit();
    states.push({label,...state});
  }
  if(width<=600){
    const pulse=await hero.evaluate(e=>{const a=e.querySelector('#flow-arrow-return').getAnimations()[0];a.pause();a.currentTime=3120*.97;return Number(getComputedStyle(a.effect.target).opacity);});
    assert.equal(pulse,1);
    await verifyFit();
  }
  // Keyboard-accessible pause/resume remains available without cosmetic controls.
  const control=hero.locator('.svgpack-control');await control.focus();await control.press('Space');
  assert.equal(await hero.getAttribute('data-paused'),'true');
  await control.press('Space');assert.equal(await hero.getAttribute('data-paused'),'false');
  await page.goto(url+'/writing/kitchen-sink/',{waitUntil:'load'});
  const specimen=await page.locator('#svg-studio-window').evaluate(e=>e.innerHTML.replace(/<button[^>]*class="code-copy-btn"[\s\S]*?<\/button>/g,''));
  assert.equal(specimen,article.markup,'Kitchen Sink must use the same IDE specimen');
  return {name,width,states,lines:article.lines,copy:article.copy};
}
