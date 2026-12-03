import { test, expect } from '@playwright/test';
import { randomUUID } from 'node:crypto';
const api='http://127.0.0.1:8000/api/v1/data';
test.beforeEach(async({page})=>{await page.addInitScript(key=>{localStorage.setItem('stocksense-workspace-key',key);},randomUUID().replaceAll('-',''));});
test.afterEach(async({page,request})=>{const key=await page.evaluate(()=>localStorage.getItem('stocksense-workspace-key')).catch(()=>null);if(key){const headers={'X-Workspace-Key':key};const response=await request.get(api+'/datasets',{headers});if(response.ok())for(const row of await response.json())await request.delete(`${api}/datasets/${row.id}`,{headers});}});

test('upload, manually map, review, process, filter, export, and persist',async({page})=>{
 await page.goto('/workspace/data');
 await page.getByLabel('Upload dataset file').setInputFiles({name:'independent-business.csv',mimeType:'text/csv',buffer:Buffer.from('When,SKU,Units Sold,Price,Unit Cost,Category,Customer ID,Extra\n2025-01-01,001,2,10,6,Services,C01,alpha\n2025-01-02,002,3,20,12,Meals,C02,beta\n2025-01-03,001,4,10,,Services,C01,gamma\n')});
 await expect(page.getByRole('heading',{name:'Map once. Unlock the right insights.'})).toBeVisible();
 const dateMapping=page.getByLabel('Map Transaction date',{exact:true});
 await expect(dateMapping).toBeVisible({timeout:15000});
 await expect(dateMapping.getByRole('option',{name:'When',exact:true})).toBeAttached();
 await dateMapping.selectOption('When');
 await page.getByLabel('Currency code').fill('USD');
 await page.getByLabel('Quantity unit').fill('orders');
 await page.getByRole('button',{name:'Validate & review'}).click();
 await expect(page.getByRole('heading',{name:'Your preprocessing plan'})).toBeVisible();
 await page.getByRole('button',{name:'Confirm & process'}).click();
 await expect(page.getByRole('heading',{name:'Analytical capabilities'})).toBeVisible();
 await page.getByRole('button',{name:'Processed records',exact:true}).click();
 await page.getByLabel('Search all processed records').fill('beta');
 await expect(page.getByText('1 matching records · Page 1')).toBeVisible();
 const downloading=page.waitForEvent('download');
 await page.getByRole('button',{name:'Export processed CSV'}).click();
 expect((await downloading).suggestedFilename()).toBe('processed-dataset.csv');
 await page.getByRole('link',{name:'Explore analytics',exact:true}).click();
 const metrics=page.getByRole('region',{name:'Calculated business metrics'});
 await expect(metrics.getByText('$120',{exact:true})).toBeVisible();
 await expect(metrics.getByText('$32',{exact:true})).toBeVisible();
 await page.getByLabel('Category filter').selectOption('Meals');
 await expect(metrics.getByText('$60',{exact:true})).toBeVisible();
 await page.getByRole('button',{name:'Reset',exact:true}).click();
 await expect(metrics.getByText('$120',{exact:true})).toBeVisible();
 await page.reload();
 await expect(metrics.getByText('$120',{exact:true})).toBeVisible();
 await page.goto('/workspace');
 await expect(page.getByRole('heading',{name:'Historical performance'})).toBeVisible();
});

test('one-click synthetic demo, chart interaction, responsive light and dark',async({page})=>{
 await page.goto('/workspace/data');
 await page.getByRole('button',{name:'Load demo dataset'}).click();
 await expect(page.getByText('2,190 processed records · INR · units')).toBeVisible();
 await page.getByRole('link',{name:'Explore analytics',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Historical performance'})).toBeVisible();
 await expect(page.getByText('2,190 matching records · INR · units')).toBeVisible();
 await page.getByLabel('Product filter').selectOption('P001');
 await expect(page.getByText('365 matching records · INR · units')).toBeVisible();
 await page.getByLabel('Trend period').selectOption('weekly');
 await expect(page.getByRole('img',{name:/Quantity \(units\) over/})).toBeVisible();
 await page.getByRole('slider',{name:'Inspect Quantity (units) period'}).focus();
 await page.keyboard.press('ArrowLeft');
 await page.setViewportSize({width:390,height:844});
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 await page.getByRole('button',{name:'Switch to dark theme'}).click();
 await expect(page.locator('html')).toHaveAttribute('data-theme','dark');
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
});

test('stock-only schema gates missing analyses; malformed file recovers',async({page})=>{
 await page.goto('/workspace/data');
 await page.getByLabel('Upload dataset file').setInputFiles({name:'empty.csv',mimeType:'text/csv',buffer:Buffer.from('quantity\n')});
 await expect(page.locator('.data-error')).toContainText('no data records',{timeout:15000});
 await page.getByLabel('Upload dataset file').setInputFiles({name:'stock.csv',mimeType:'text/csv',buffer:Buffer.from('sku,stock\nX,10\nY,15\n')});
 await page.getByRole('button',{name:'Validate & review'}).click();
 await page.getByRole('button',{name:'Confirm & process'}).click();
 await expect(page.getByText('Needs usable date + quantity values in the same record')).toBeVisible();
 await page.getByRole('link',{name:'Explore analytics',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Historical inventory'})).toBeVisible();
 await expect(page.getByText('No usable revenue (inr) values in this selection.')).toBeVisible();
 await page.getByLabel('From date').fill('2030-01-01');
 await expect(page.getByText('No records match these filters.',{exact:false})).toBeVisible();
});

test('data service and schema failure recover through Retry',async({page})=>{
 await page.route('**/api/v1/data/**',route=>route.abort());
 await page.goto('/workspace/data');
 await expect(page.locator('.data-error')).toContainText('unavailable');
 await page.unroute('**/api/v1/data/**');
 await page.getByRole('button',{name:'Retry',exact:true}).click();
 await page.getByLabel('Upload dataset file').setInputFiles({name:'recovery.csv',mimeType:'text/csv',buffer:Buffer.from('qty\n2\n')});
 await expect(page.getByLabel('Map Sales quantity',{exact:true})).toHaveValue('qty');
 await page.getByRole('button',{name:'Validate & review'}).click();
 await page.getByRole('button',{name:'Confirm & process'}).click();
 await expect(page.getByRole('heading',{name:'Analytical capabilities'})).toBeVisible();
});
