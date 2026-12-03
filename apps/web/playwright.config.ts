import { defineConfig, devices } from '@playwright/test';
export default defineConfig({
  testDir: './tests',
  expect: { timeout: 15000 },
  use: { baseURL: 'http://127.0.0.1:3000', trace: 'retain-on-failure' },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    { command: process.env.STOCKSENSE_E2E_PRODUCTION==='1' ? 'npm run start' : 'npm run dev', url: 'http://127.0.0.1:3000', reuseExistingServer: !process.env.CI && process.env.STOCKSENSE_E2E_PRODUCTION!=='1' },
    { command: '../../.venv/bin/python -m uvicorn app.main:app --app-dir ../api --host 127.0.0.1 --port 8000', url: 'http://127.0.0.1:8000/api/v1/health', reuseExistingServer: !process.env.CI && process.env.STOCKSENSE_E2E_PRODUCTION!=='1' },
  ],
});
