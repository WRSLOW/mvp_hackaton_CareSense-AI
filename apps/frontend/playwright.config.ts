import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: '../../tests/e2e',
  timeout: 45_000,
  use: {
    baseURL: process.env.PW_BASE_URL || 'http://127.0.0.1:5174',
    headless: true,
  },
})
