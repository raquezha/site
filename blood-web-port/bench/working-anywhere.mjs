import assert from 'node:assert/strict';
export async function verifyWorkingAnywhere(page,width,name,out,url){
  await page.goto(url+'/writing/working-anywhere/', {waitUntil:'load'});
  const scene=page.locator('#astronaut-mowing');
  const stage=scene.locator('.grass-scene');
  assert.equal(await scene.evaluate(e=>{ const p=[...document.querySelectorAll('p')].find(p=>p.textContent.includes('On December 27, 2026,'));return !!p && !!(e.compareDocumentPosition(p)&Node.DOCUMENT_POSITION_FOLLOWING); }),true,'The astronaut figure precedes the opening paragraph');
  const state=()=>scene.evaluate(e=>{
    const img=e.querySelector('img'), button=e.querySelector('.grass-scene'), svg=e.querySelector('svg');
    const a=button.getBoundingClientRect(),b=svg.getBoundingClientRect();
    return {loaded:img.complete&&img.naturalWidth===1600,overflow:document.documentElement.scrollWidth>innerWidth,aligned:Math.abs(a.width-b.width)<1&&Math.abs(a.height-b.height)<1,leaves:svg.querySelectorAll('.grass-clipping').length,animations:[...svg.querySelectorAll('.grass-clipping')].flatMap(leaf=>leaf.getAnimations()).length,paused:e.dataset.still};
  });
  assert.deepEqual(await state(),{loaded:true,overflow:false,aligned:true,leaves:26,animations:0,paused:'true'});
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.reload({waitUntil:'load'});
  assert.deepEqual(await state(),{loaded:true,overflow:false,aligned:true,leaves:26,animations:26,paused:'false'});
  const movement=await scene.evaluate(async e=>{
    const a=e.querySelector('.grass-clipping').getAnimations()[0];const t=a.effect.getTiming();
    a.pause();await a.ready;a.currentTime=t.duration*3.3+t.delay;const first=getComputedStyle(a.effect.target).transform;
    a.currentTime=t.duration*3.7+t.delay;const second=getComputedStyle(a.effect.target).transform;
    const diagnostic={first,second,name:a.animationName,timing:t,keys:a.effect.getKeyframes(),style:a.effect.target.getAttribute('style'),progress:a.effect.getComputedTiming().progress};a.play();return diagnostic;
  });
  assert.notEqual(movement.first,movement.second,JSON.stringify({name,width,...movement}));
  assert.equal(await scene.locator('#grass-moon').count(),1);
  assert.equal(await scene.locator('#rxr-helmet-mark').count(),1);
  assert.equal(await scene.locator('#xtep-left-shoe').count(),1);
  assert.equal(await scene.locator('#xtep-right-shoe').count(),1);
  assert.equal(await scene.locator('.canopy-leaf').count(),3);
  assert.equal(await scene.locator('.canopy-leaf').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),3);
  assert.equal(await scene.locator('.ground-sway').count(),6);
  assert.equal(await scene.locator('.ground-sway').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),6);
  assert.equal(await scene.locator('.breeze-sweep').count(),4);
  assert.equal(await scene.locator('.breeze-sweep').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),4);
  const breezeTravel=await scene.locator('.breeze-sweep').first().evaluate(async e=>{
    const a=e.getAnimations()[0]; a.pause(); await a.ready;
    a.currentTime=3000; const left=new DOMMatrix(getComputedStyle(e).transform);
    a.currentTime=6700; const right=new DOMMatrix(getComputedStyle(e).transform);
    a.currentTime=4200; const mid=new DOMMatrix(getComputedStyle(e).transform);
    a.play();return [left.m41,right.m41,left.m42,mid.m42,right.m42];
  });
  assert.ok(breezeTravel[1]>breezeTravel[0]+500,'Wind visibly crosses the garden');
  assert.ok(Math.max(...breezeTravel.slice(2))-Math.min(...breezeTravel.slice(2))>10,'Wind swerves vertically as it sweeps');
  const windPath=scene.locator('#garden-breeze path').first();
  const shapeBefore=await windPath.getAttribute('d');
  await page.waitForFunction(before=>document.querySelector('#garden-breeze path').getAttribute('d')!==before,shapeBefore,{timeout:2500});
  assert.notEqual(await windPath.getAttribute('d'),shapeBefore,'Wind curls continuously rather than translating a fixed line');
  const lengths=await scene.locator('.breeze-sweep').first().evaluate(async e=>{
    const a=e.getAnimations()[0]; a.pause(); await a.ready; const result=[];
    for(const t of [1700,4700,8000]){
      a.currentTime=t; await new Promise(r=>setTimeout(r,110));
      result.push(e.querySelector('path').getTotalLength());
    }
    a.play();return result;
  });
  assert.ok(lengths[1]>lengths[0]*1.8 && lengths[1]>lengths[2]*1.8,'Gust grows while travelling and contracts at the end: '+lengths);



  assert.equal(await page.locator('a[href="https://hellopoetry.com/poem/2228007/likha?from=list.word-sasamahan"]').textContent(),'LIKHÂ');


  assert.equal(await scene.locator('#toby-mission-patch').count(),1);
  assert.equal(await scene.locator('#raquezha-mission-patch text').textContent(),'raquezha');
  assert.equal(await scene.locator('.grass-star').count(),5);
  const stars=await scene.locator('.grass-star path').evaluateAll(a=>a.map(e=>({html:e.outerHTML,anim:getComputedStyle(e).animation,style:e.closest('figure').querySelector('style').textContent.split('grass-star').slice(1).map(v=>v.slice(0,240)),n:e.getAnimations().length})));assert.equal(stars.reduce((n,e)=>n+e.n,0),5,JSON.stringify(stars[0]));
  await page.waitForFunction(()=>document.querySelector('#grass-meteor').dataset.active==='true',null,{timeout:6500});
  assert.equal(await scene.locator('#grass-meteor').evaluate(e=>e.getAnimations().length),1);
  const landing=await scene.locator('#grass-meteor').evaluate(async e=>{
    const a=e.getAnimations()[0]; const spark=e.querySelector('.grass-meteor-spark').getAnimations()[0];a.pause();spark.pause();await Promise.all([a.ready,spark.ready]);
    a.currentTime=1850;spark.currentTime=1850;
    const p=e.parentElement;const transform=getComputedStyle(e).transform;
    const result={target:Number(p.dataset.catTarget),location:p.getAttribute('transform'),transform,spark:Number(getComputedStyle(spark.effect.target).opacity)};
    a.play();spark.play();return result;
  });
  assert.ok(landing.target>=0&&landing.target<8);
  assert.equal(landing.transform,'matrix(1, 0, 0, 1, 0, 0)');
  assert.ok(landing.spark>.2,'Meteor spark visible at cat head');

  const fireworks=await scene.locator('.grass-firework').evaluateAll(async groups=>{
    const animations=groups.map(e=>e.getAnimations()[0]);
    if(animations.some(a=>!a))return [];
    animations.forEach(a=>a.pause());await Promise.all(animations.map(a=>a.ready));
    const states=[];
    for(const t of [4900,5800,7800,9800,11500]){
      animations.forEach(a=>a.currentTime=t);
      states.push(groups.map(g=>Number(getComputedStyle(g).opacity)>.1));
    }
    animations.forEach(a=>{a.currentTime=0;a.play();});
    return states;
  });
  assert.deepEqual(fireworks,[[false,false,false],[true,false,false],[false,true,false],[false,false,true],[false,false,false]],'Five seconds of quiet, followed by three non-overlapping bursts');
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>document.querySelector('#astronaut-mowing').dataset.still==='true');
  assert.equal(await scene.locator('.grass-star path').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),0);
  assert.equal(await scene.locator('#grass-meteor').evaluate(e=>e.getAnimations().length),0);
  assert.equal(await scene.locator('.grass-firework').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),0);
  assert.equal(await scene.locator('.canopy-leaf').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),0);
  assert.equal(await scene.locator('.ground-sway').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),0);
  assert.equal(await scene.locator('.breeze-sweep').evaluateAll(a=>a.flatMap(e=>e.getAnimations()).length),0);
  const throne=page.locator('#timeline-throne'), timeline=throne.locator('#timeline-scene');
  const voices={Toby:'ngaawwww',Owing:'......',Milky:'mmmnnggg',Nuca:'aaaaaangggww',Porki:'hsss kssss kssss',Prince:'meeow meeeoww meoww',Cookie:'meow ~~~',Chunky:'maaaaaaaaaawwwwwww maaawwww!!'};
  assert.equal(await page.locator('#timeline-pause').count(),0);
  // The garden's reclining Prince and standing Milky retain their original hitboxes.
  for(const [cat,mx,my] of [['Prince','70.15%','81.46%'],['Milky','74.43%','47.16%']]){
    const target=scene.locator('button[data-cat="'+cat+'"]');
    assert.equal(await target.getAttribute('aria-label'),cat);
    assert.equal(await target.getAttribute('data-mx'),mx);
    assert.equal(await target.getAttribute('data-my'),my);
  }
  for(const [fig,caption] of [[scene,'Click or tap a cat.'],[throne,'Work as timelines and it follows me everywhere']]){
    await fig.scrollIntoViewIfNeeded();
    assert.equal(await fig.locator('button[data-cat]').count(),8);
    assert.equal(await fig.locator('figcaption').textContent(),caption);
    for(const [cat,voice] of Object.entries(voices)){
      const target=fig.locator('button[data-cat="'+cat+'"]');
      await target.click();
      assert.equal(await fig.locator('.cat-voice').textContent(),voice);
      assert.ok(await fig.locator('.cat-voice').evaluate(e=>e.getAnimations().length===0),'Reduced-motion speech has no animated movement');
    }
    await fig.locator('button[data-cat="Toby"]').focus();
    await fig.locator('button[data-cat="Toby"]').press('Enter');
    assert.equal(await fig.locator('.cat-voice').textContent(),voices.Toby);
  }
  await throne.scrollIntoViewIfNeeded();
  await page.waitForFunction(()=>{const i=document.querySelector('#timeline-throne img');return i.complete&&i.naturalWidth>0;});
  assert.equal(await timeline.getAttribute('data-paused'),'true');
  assert.equal(await timeline.locator('.thread').count(),8);
  assert.equal(await timeline.locator('.moving-star').count(),8);
  assert.equal(await timeline.evaluate(e=>{const i=e.querySelector('img').getBoundingClientRect(),s=e.querySelector('svg').getBoundingClientRect();return Math.abs(i.width-s.width)<1&&Math.abs(i.height-s.height)<1&&document.documentElement.scrollWidth<=innerWidth;}),true);
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.waitForFunction(()=>document.querySelector('#timeline-scene').dataset.paused==='false');
  const firstDot=timeline.locator('.moving-star').first();
  await page.waitForFunction(()=>document.querySelector('#timeline-throne .moving-star').hasAttribute('cx'));
  const initial=await firstDot.getAttribute('cx');
  await page.waitForFunction(x=>document.querySelector('#timeline-throne .moving-star').getAttribute('cx')!==x,initial);
  await timeline.locator('button[data-cat="Porki"]').click();
  assert.equal(await timeline.locator('.cat-voice').textContent(),voices.Porki);
  assert.equal(await timeline.locator('.pulse-star').count(),0,'A cat click talks, not a timeline spark');
  assert.equal(await timeline.locator('.cat-voice').evaluate(e=>e.getAnimations().length),1);
  await timeline.click({position:{x:30,y:20}});
  assert.equal(await timeline.locator('.pulse-star').count(),1);
  await timeline.focus();await timeline.press('Enter');
  assert.equal(await timeline.locator('.pulse-star').count(),2);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(()=>document.querySelector('#timeline-scene').dataset.paused==='true');
  const stopped=await firstDot.getAttribute('cx');await page.waitForTimeout(160);assert.equal(await firstDot.getAttribute('cx'),stopped);
  return {name,width,leaves:26,keyboard:true,click:true,reducedMotion:true,timelines:8,cats:16};
}
