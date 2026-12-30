import {defineConfig,devices} from '@playwright/test';
export default defineConfig({
 testDir:'test-fixture',testMatch:'screenshots.spec.ts',workers:1,reporter:'list',
 snapshotPathTemplate: '{testDir}/reference-snapshots/{arg}{ext}',
 expect:{toHaveScreenshot:{maxDiffPixelRatio:0.02,animations:'disabled'}},
 use:{baseURL:process.env.BLOOD_URL??'http://127.0.0.1:4322/',...devices['Desktop Chrome'],deviceScaleFactor:2,
 launchOptions:{executablePath:process.env.CHROMIUM??'/usr/bin/chromium',args:['--no-sandbox']}},
});
