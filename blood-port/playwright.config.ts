import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
 testDir:'test-fixture',
 fullyParallel:false,
 workers:2,
 retries:0,
 reporter:'list',
 timeout:30000,
 use:{
  baseURL:process.env.BLOOD_URL??'http://127.0.0.1:4322/',
  ...devices['Desktop Chrome'],
  launchOptions:{executablePath:process.env.CHROMIUM??'/usr/bin/chromium',args:['--no-sandbox']},
  deviceScaleFactor:2,
 },
});
