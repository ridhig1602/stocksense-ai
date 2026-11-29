import { chromium } from '@playwright/test';
import { mkdir, writeFile } from 'node:fs/promises';
import { randomUUID } from 'node:crypto';
const out='docs/screenshots/phase-2';await mkdir(out,{recursive:true});
const browser=await chromium.launch();
const context=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
const key=randomUUID().replaceAll('-','');
await context.addInitScript(key=>localStorage.setItem('stocksense-workspace-key',key),key);
const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',message=>{if(message.type()==='error')errors.push(message.text());});
const base='http://127.0.0.1:3000';const api='http://127.0.0.1:8000/api/v1/data';const headers={'X-Workspace-Key':key};
const screens=[];
async function shot(name,fullPage=false){await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(450);await page.screenshot({path:`${out}/${name}.png`,fullPage});screens.push(name);if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw new Error(`Horizontal overflow: ${name}`);}
try{
 await page.goto(base+'/workspace/data');await page.getByRole('button',{name:'Load demo dataset'}).click();await page.getByRole('heading',{name:'Analytical capabilities'}).waitFor();
 await shot('quality-desktop-light');await shot('quality-desktop-light-full',true);
 await page.getByRole('button',{name:'Switch to dark theme'}).click();await shot('quality-desktop-dark');
 await page.getByRole('link',{name:'Explore analytics',exact:true}).click();await page.getByRole('heading',{name:'Historical performance'}).waitFor();
 await shot('analytics-desktop-dark');await shot('analytics-desktop-dark-full',true);
 await page.getByRole('button',{name:'Switch to light theme'}).click();await shot('analytics-desktop-light');await shot('analytics-desktop-light-full',true);
 await page.getByRole('heading',{name:'Seasonal demand map'}).scrollIntoViewIfNeeded();await shot('seasonality-desktop-light');
 await page.setViewportSize({width:390,height:844});await page.evaluate(()=>scrollTo(0,0));await shot('analytics-mobile-light',true);await shot('analytics-mobile-light-top');
 await page.getByRole('button',{name:'Switch to dark theme'}).click();await shot('analytics-mobile-dark',true);await page.locator('.analytics-kpis').scrollIntoViewIfNeeded();await shot('analytics-mobile-dark-metrics');
 await page.goto(base+'/workspace/data');await page.getByRole('heading',{name:'Analytical capabilities'}).waitFor();await shot('quality-mobile-dark',true);
 await page.getByRole('button',{name:'Switch to light theme'}).click();await shot('quality-mobile-light',true);
 await page.setViewportSize({width:1440,height:1000});
 await page.getByLabel('Upload dataset file').setInputFiles({name:'mapping-example.csv',mimeType:'text/csv',buffer:Buffer.from('Order Date,SKU,Units Sold,Price,Region,Custom Note\n2025-01-01,A,2,20,North,example\n2025-01-02,B,3,12,South,example\n2025-01-03,A,,20,North,review missing quantity\n')});
 await page.getByRole('heading',{name:'Map once. Unlock the right insights.'}).waitFor();await shot('mapping-desktop-light',true);
 await page.getByRole('button',{name:'Validate & review'}).click();await page.getByRole('heading',{name:'Your preprocessing plan'}).waitFor();await page.getByRole('heading',{name:'Your preprocessing plan'}).scrollIntoViewIfNeeded();await shot('validation-desktop-light');
 await page.setViewportSize({width:390,height:844});await page.evaluate(()=>scrollTo(0,0));await shot('mapping-mobile-light',true);
 await writeFile(`${out}/capture-report.json`,JSON.stringify({screenshots:screens,page_errors:errors,viewports:['1440x1000','390x844'],data:'Synthetic demonstration only'},null,2));
 if(errors.length)throw new Error(errors.join('\n'));
 console.log(JSON.stringify({screenshots:screens.length,page_errors:errors}));
}finally{
 const response=await context.request.get(api+'/datasets',{headers});
 if(response.ok())for(const d of await response.json())await context.request.delete(`${api}/datasets/${d.id}`,{headers});
 await browser.close();
}
