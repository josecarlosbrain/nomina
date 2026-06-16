import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 60000,
  retries: 0,
  workers: 1,
  use: {
    baseURL: "http://localhost:8765",
    extraHTTPHeaders: {
      "Content-Type": "application/json",
    },
  },
});
