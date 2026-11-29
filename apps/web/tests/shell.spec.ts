import { test, expect } from '@playwright/test';
test('landing, real API connectivity, and functional module navigation', async ({ page }) => {
 await page.goto('/');
 await page.getByRole('link', { name: 'Explore the workspace' }).click();
 await expect(page.getByRole('heading', { name: 'Executive dashboard', exact: true })).toBeVisible();
 await expect(page.getByText('FastAPI is online · API v0.1.0')).toBeVisible();
 await page.getByRole('link', { name: 'Demand forecasts', exact: true }).click();
 await expect(page.getByRole('heading', { name: 'Demand forecasts', exact: true })).toBeVisible();
 await page.getByRole('button', { name: 'Switch to dark theme' }).click();
 await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
 await page.reload();
 await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
});
test('backend unavailable is actionable and retry recovers', async ({ page }) => {
 await page.route('**/api/v1/health', route => route.abort());
 await page.goto('/workspace');
 await expect(page.getByText(/Backend unavailable/)).toBeVisible();
 await page.unroute('**/api/v1/health');
 await page.getByRole('button', { name: 'Check connection' }).click();
 await expect(page.getByText('FastAPI is online · API v0.1.0')).toBeVisible();
});
test('mobile shell fits viewport and navigation remains accessible', async ({ page }) => {
 await page.setViewportSize({ width: 390, height: 844 });
 await page.goto('/workspace');
 expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
 await page.getByRole('link', { name: 'Reports', exact: true }).click();
 await expect(page.getByRole('heading', { name: 'Reports', exact: true })).toBeVisible();
});
