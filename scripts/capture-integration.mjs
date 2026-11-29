import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {randomUUID} from 'node:crypto';
const out='docs/screenshots/integration';await mkdir(out,{recursive:true});
const browser=await chromium.launch();const context=await browser.newContext({viewport:{width:1440,height:1000}});const page=await context.newPage();
const key=randomUUID().replaceAll('-','');await context.addInitScript(key=>localStorage.setItem('stocksense-workspace-key',key),key);const headers={'X-Workspace-Key':key};const api='http://127.0.0.1:8000/api/v1/data';const base='http://127.0.0.1:3000';const errors=[];
page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
async function shot(name){await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(350);if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Overflow '+name);await page.screenshot({path:`${out}/${name}.png`});}
try{
 await page.goto(base+'/workspace');await page.getByRole('button',{name:'Launch live demo',exact:true}).click();await page.getByRole('heading',{name:'Demand outlook'}).waitFor();
 await page.getByRole('link',{name:'ML Laboratory',exact:true}).click();await page.getByRole('heading',{name:'Model comparison',exact:true}).waitFor();await shot('laboratory-desktop-light');
 await page.getByRole('button',{name:'Switch to dark theme'}).click();await page.getByRole('link',{name:'Demand forecasts',exact:true}).click();await page.getByRole('heading',{name:'Demand outlook'}).waitFor();await shot('forecast-desktop-dark');
 await page.setViewportSize({width:390,height:844});await page.getByRole('link',{name:'Inventory intelligence',exact:true}).click();await page.getByRole('heading',{name:'Replenishment decisions'}).waitFor();await shot('inventory-mobile-dark');
 for(const module of ['scenarios','copilot','reports']){await page.goto(`${base}/workspace/${module}`);await page.locator('.intelligence-module .panel').first().waitFor();if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))throw Error('Overflow '+module);}
 await writeFile(`${out}/capture-report.json`,JSON.stringify({screenshots:3,page_and_console_errors:errors,viewports:['1440x1000','390x844'],data:'Synthetic demonstration only'},null,2));if(errors.length)throw Error(errors.join('\n'));console.log('Three UI captures; no errors or viewport overflow.');
}finally{const r=await context.request.get(api+'/datasets',{headers});if(r.ok())for(const d of await r.json())await context.request.delete(`${api}/datasets/${d.id}`,{headers});await browser.close();}
