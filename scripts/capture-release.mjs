/** Local production servers must be running. Captures synthetic data only. */
import {chromium} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {randomUUID} from 'node:crypto';
const out=new URL('../docs/submission/screenshots/',import.meta.url);
await mkdir(out,{recursive:true});
const browser=await chromium.launch();
const context=await browser.newContext({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
const key=randomUUID().replaceAll('-','');
await context.addInitScript(key=>localStorage.setItem('stocksense-workspace-key',key),key);
const page=await context.newPage();const errors=[],views=[],captures=[];
page.on('pageerror',e=>errors.push(e.message));
const routes=['','workspace','workspace/data','workspace/analytics','workspace/laboratory','workspace/forecasts','workspace/inventory','workspace/scenarios','workspace/copilot','workspace/reports'];
const shots={'desktop-dark:':'landing-desktop-dark','desktop-light:workspace/data':'data-studio-desktop-light','desktop-light:workspace/analytics':'analytics-desktop-light','desktop-dark:workspace/laboratory':'laboratory-desktop-dark','desktop-dark:workspace/forecasts':'forecast-desktop-dark','mobile-light:workspace/inventory':'inventory-mobile-light'};
try {
 await page.goto('http://127.0.0.1:3000/');
 await page.locator('.brand-intro').waitFor({state:'detached'});
 await page.getByRole('button',{name:'Launch live demo',exact:true}).click();
 await page.getByRole('heading',{name:'Demand outlook'}).waitFor();
 for(const [size,viewport] of [['desktop',{width:1440,height:1000}],['mobile',{width:390,height:844}]]){
  await page.setViewportSize(viewport);
  for(const theme of ['dark','light']){
   await page.evaluate(t=>localStorage.setItem('stocksense-theme',t),theme);
   for(const route of routes){
    const response=await page.goto('http://127.0.0.1:3000/'+route);
    if(!response.ok())throw Error(`HTTP ${response.status()} ${route}`);
    await page.waitForLoadState('networkidle');
    await page.locator('.brand-intro').waitFor({state:'detached'});
    await page.evaluate(()=>document.fonts.ready);
    const state=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,theme:document.documentElement.dataset.theme}));
    if(state.scroll>state.width||state.theme!==theme)throw Error(JSON.stringify({route,size,theme,...state}));
    views.push({route:route||'/',size,theme,...state});
    const shot=shots[`${size}-${theme}:${route}`];
    if(shot){await page.screenshot({path:new URL(shot+'.png',out).pathname,animations:'disabled',fullPage:shot==='forecast-desktop-dark'||shot==='laboratory-desktop-dark'});captures.push(shot+'.png');}
   }
  }
 }
 if(errors.length)throw Error(errors.join('\n'));
 await writeFile(new URL('../results/layout-verification.json',out),JSON.stringify({checked_at:new Date().toISOString(),frontend:'Next.js production server',views,captures,pageErrors:errors},null,2)+'\n');
 console.log(JSON.stringify({views:views.length,screenshots:captures.length,pageErrors:errors}));
}finally{
 const base='http://127.0.0.1:8000/api/v1/data/datasets';
 const headers={'X-Workspace-Key':key};const response=await context.request.get(base,{headers});
 if(response.ok())for(const d of await response.json())await context.request.delete(base+'/'+d.id,{headers});
 await browser.close();
}
