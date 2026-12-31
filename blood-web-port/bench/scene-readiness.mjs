// Wait for lazy scene frames to mount and report their layout before measuring a page.
export async function waitForSceneReadiness(page, timeout = 12000) {
  await page.evaluate(() => {
    for (const frame of document.querySelectorAll('iframe.scene-iframe')) frame.loading = 'eager';
  });
  await page.waitForFunction(() => [...document.querySelectorAll('iframe.scene-iframe')].every(frame => {
    const doc = frame.contentDocument;
    const height = doc?.documentElement?.getBoundingClientRect().height;
    return doc?.readyState === 'complete' && doc.fonts.status === 'loaded' &&
      !!doc.querySelector('svg') && height > 0 &&
      Math.ceil(height) === Number.parseFloat(frame.style.height);
  }), null, { timeout });
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}
