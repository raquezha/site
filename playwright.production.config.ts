import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  testMatch: "tokens.spec.ts",
  reporter: "list",
});
