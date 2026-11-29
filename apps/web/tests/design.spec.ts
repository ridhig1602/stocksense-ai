import { test, expect } from '@playwright/test';

test('official logo geometry, unique gradients, and public brand assets', async ({ page, request }) => {
  await page.goto('/');
  await page.locator('.brand-intro').waitFor({ state:'detached' });
  const logos=page.locator('svg.logo-symbol');
  expect(await logos.count()).toBeGreaterThan(3);
  for(const logo of await logos.all()) {
    await expect(logo).toHaveAttribute('viewBox','0 0 100 85');
    await expect(logo.locator('circle')).toHaveCount(5);
    await expect(logo.locator('.logo-path')).toHaveAttribute('d','M15 65 L15 38 L34 49 L49 24 L67 35 L85 10');
  }
  const ids=await page.locator('svg.logo-symbol linearGradient').evaluateAll(nodes=>nodes.map(n=>n.id));
  expect(new Set(ids).size).toBe(ids.length);
  for(const path of ['logo.svg','logo-light.svg','logo-dark.svg','logo.png','favicon.svg','icon-180.png','icon-192.png','icon-512.png','social.png']) {
    expect((await request.get(`/brand/${path}`)).status()).toBe(200);
  }
});
test('intro dismisses automatically within its short duration', async ({ page })=>{
  await page.goto('/');
  await expect(page.locator('.brand-intro')).toBeVisible();
  await expect(page.locator('.brand-intro')).toHaveCount(0, { timeout:3000 });
});
test('intro is skippable, session-only, and omitted for reduced motion', async ({ page })=>{
  await page.goto('/');
  await page.getByRole('button',{name:'Skip introduction'}).click();
  await expect(page.locator('.brand-intro')).toHaveCount(0);
  await page.reload();
  await expect(page.locator('.brand-intro')).toHaveCount(0);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.evaluate(()=>sessionStorage.clear());
  await page.reload();
  await expect(page.locator('.brand-intro')).toHaveCount(0);
  await expect(page.getByRole('heading',{name:'Stop guessing. Start predicting.'})).toBeVisible();
});
test('interactive illustrative previews and light theme work', async ({ page })=>{
  await page.goto('/');
  await page.getByRole('button',{name:'90D',exact:true}).click();
  await expect(page.getByRole('img',{name:'Illustrative 90-day demand curve; not a trained forecast'})).toBeVisible();
  await page.getByRole('button',{name:'Inventory',exact:true}).click();
  await expect(page.getByText('Corrugated box', {exact:true})).toBeVisible();
  await page.getByRole('button',{name:'Which model should I trust?'}).click();
  await expect(page.locator('.copilot-answer')).toContainText('chronological validation');
  await page.getByRole('button',{name:'Retail',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Make room for what sells.'})).toBeVisible();
  await page.getByRole('button',{name:'Switch to light theme'}).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme','light');
});
test('command palette keyboard navigation, empty results, escape, focus restoration', async ({ page })=>{
  await page.goto('/workspace');
  // Wait for the hydrated workspace shell before sending the global shortcut.
  // This avoids a production-only race where navigation completes before the
  // command-menu key listener has been attached.
  await expect(page.getByRole('button',{name:'Search workspace'})).toBeVisible();
  await page.keyboard.press('Control+k');
  const input=page.getByRole('combobox',{name:'Search modules'});
  await expect(input).toBeFocused();
  await input.fill('no-such-module');
  await expect(page.getByText('No matching modules')).toBeVisible();
  await input.fill('');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/workspace\/data$/);
  await page.getByRole('button',{name:'Search workspace'}).click();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button',{name:'Search workspace'})).toBeFocused();
});
test('responsive landing navigation and reduced-motion scroll at mobile and tablet', async ({ page })=>{
  await page.emulateMedia({reducedMotion:'reduce'});
  for(const width of [390,768]) {
    await page.setViewportSize({width,height:900});
    await page.goto('/');
    await page.getByRole('button',{name:'Open menu',exact:true}).click();
    await page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'For your business'}).click();
    await expect(page.getByRole('heading',{name:'Big-picture intelligence. Everyday business decisions.'})).toBeVisible();
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  }
});
test('sidebar collapse, route guard, and API loading state', async ({ page })=>{
  await page.route('**/api/v1/health',async route=>{
    await new Promise(resolve=>setTimeout(resolve,700));
    await route.continue();
  });
  await page.goto('/workspace');
  await expect(page.getByText('Checking the FastAPI service…')).toBeVisible();
  await expect(page.getByText('FastAPI is online · API v0.1.0')).toBeVisible();
  await page.getByRole('button',{name:'Collapse navigation'}).click();
  await page.getByRole('link',{name:'Business Copilot',exact:true}).click();
  await expect(page.getByRole('heading',{name:'Business Copilot',exact:true})).toBeVisible();
  const response=await page.goto('/workspace/not-a-module');
  expect(response?.status()).toBe(404);
});
