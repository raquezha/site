import { chromium } from 'playwright';
import { strict as assert } from 'node:assert';
import { fixtureRoutes } from '../../blood-port/font-routes.mjs';
import { waitForSceneReadiness } from './scene-readiness.mjs';

const ports = (process.env.READINESS_TEST_PORTS ?? '4321,4322,4323').split(',');
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM, headless: true, args: ['--no-sandbox'] });
try {
  for (const port of ports) {
    const url = 'http://127.0.0.1:' + port + '/writing/kitchen-sink/';
    for (const mode of ['normal', 'delayed', 'blocked']) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
      await fixtureRoutes(context);
      if (mode !== 'normal') await context.route('**/writing/kitchen-sink/iframe**', async route => {
        if (mode === 'blocked') return route.abort();
        await new Promise(resolve => setTimeout(resolve, 600));
        await route.continue();
      });
      const page = await context.newPage();
      await page.goto(url, { waitUntil: 'load' });
      const frameCount = await page.locator('iframe.scene-iframe').count();
      assert.ok(frameCount > 0, 'Kitchen sink must contain scene fixtures');
      if (mode === 'blocked') {
        await assert.rejects(waitForSceneReadiness(page, 1500));
      } else {
        await waitForSceneReadiness(page);
        assert.equal(await page.locator('iframe.scene-iframe').count(), frameCount);
        assert.ok(await page.evaluate(() => [...document.querySelectorAll('iframe.scene-iframe')].every(f => f.getBoundingClientRect().height > 0)));
      }
      console.log(port, mode, 'passed');
      await context.close();
    }
  }
} finally {
  await browser.close();
}
