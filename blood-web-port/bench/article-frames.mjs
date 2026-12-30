// Explicit fixtures for the published Blood article, not a generic iframe exemption.
import { strict as assert } from 'node:assert';
import path from 'node:path';

export const articleFramePaths = new Set([
  '/images/blood/blood-live-demo.html',
  '/images/blood/blood-code-compare.html',
  '/images/blood/blood-site-compare.html',
  '/images/blood/blood-catalog-journey.html',
]);

export async function verifyArticleFrames(page, width, name, out) {
  const samples = [];
  const screenshot = async (frame, contents, scene, state, observed) => {
    // Wait for the parent's resize listener to settle before capturing.
    await contents.locator('#root').evaluate(el => document.fonts.ready.then(() => el.getBoundingClientRect().height));
    await page.waitForTimeout(120);
    const file = `article-${scene}-${width}-${state}-${name}.png`;
    await frame.screenshot({path:path.join(out,file),animations:'disabled'});
    samples.push({name,width,scene,state,observed,file});
  };
  const frameFor = async scene => {
    const selector = `iframe[src="/images/blood/${scene}.html"]`;
    const frame = page.locator(selector);
    assert.equal(await frame.count(),1);
    await frame.scrollIntoViewIfNeeded();
    const contents = page.frameLocator(selector);
    await contents.locator('#root').waitFor({state:'visible'});
    return [frame,contents];
  };
  {
    const [frame,f] = await frameFor('blood-live-demo');
    await f.locator('#engine').waitFor({state:'visible'});
    await f.locator('#scrub').fill('0');
    for (const day of [0,6,12]) {
      await f.locator('#scrub').fill(String(day));
      assert.equal(await f.locator('#scrub').inputValue(),String(day));
      const observed = await Promise.all(['#day','#roundedBalance','#bloodBalance','#engine'].map(sel=>f.locator(sel).textContent()));
      assert.ok(observed.every(Boolean));
      if(day===12) { assert.match(observed[1],/1\.00/); assert.match(observed[2],/0\.08/); }
      await screenshot(frame,f,'wasm',String(day),observed);
    }
  }
  {
    const [frame,f] = await frameFor('blood-code-compare');
    for(const [state,regex] of [['before',/6\.771%/],['after',/0\.915%/]]){
      await f.locator('#'+state).click(); assert.equal(await f.locator('#'+state).getAttribute('aria-pressed'),'true');
      const observed=await f.locator('#result').innerText();assert.match(observed,regex);
      await screenshot(frame,f,'highlight',state,observed);
    }
  }
  {
    const [frame,f] = await frameFor('blood-site-compare');
    await screenshot(frame,f,'site','hidden',await f.locator('#captionA').innerText());
    if(await f.locator('#tabB').isVisible()){await f.locator('#tabB').click(); assert.equal(await f.locator('#tabB').getAttribute('aria-pressed'),'true');}
    await f.locator('#reveal').click();assert.equal(await f.locator('#reveal').getAttribute('aria-pressed'),'true');
    const observed=await f.locator('#result').innerText();assert.match(observed,/100% match/);
    await screenshot(frame,f,'site','revealed',observed);
    await f.locator('#reveal').click();assert.equal(await f.locator('#reveal').getAttribute('aria-pressed'),'false');
  }
  {
    const [frame,f] = await frameFor('blood-catalog-journey');
    for(const [state,value] of ['90/100','100/100','PR #290 merged'].entries()){
      const button=f.locator(`[data-step="${state}"]`);await button.click();assert.equal(await button.getAttribute('aria-pressed'),'true');
      const observed=await f.locator('#score').innerText();assert.equal(observed,value);
      await screenshot(frame,f,'catalog',String(state),observed);
    }
  }
  return samples;
}
