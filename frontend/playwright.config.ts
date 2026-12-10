import { defineConfig } from "@playwright/test";
import { fileURLToPath } from "node:url";
const root = fileURLToPath(new URL("../", import.meta.url));
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  retries: 0,
  timeout: 30000,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:8917",
    viewport: { width: 1440, height: 1050 },
    reducedMotion: "reduce",
    // Only the disposable GitHub-hosted Linux runner uses Playwright's default.
    // Local runs retain Chromium process isolation; no host policy is changed.
    launchOptions: { chromiumSandbox: process.env.GITHUB_ACTIONS !== "true" },
  },
  webServer: {
    command: ".venv/bin/python scripts/browser_stack.py",
    cwd: root,
    url: "http://127.0.0.1:8917/api/health",
    reuseExistingServer: false,
    timeout: 30000,
  },
});
