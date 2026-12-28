const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||undefined});
 try{
  const page=await browser.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  await page.goto(pathToFileURL('Paper-Dish.html').href);
  await page.waitForFunction(()=>!document.querySelector('#lang').disabled);
  assert.equal(await page.locator('.dish').count(),4);
  await page.click('#lang');
  assert.equal(await page.textContent('#report'),'Report');
  await page.click('[data-n="90"]');
  await page.click('#random');await page.click('#open');await page.click('#finish');
  assert.match(await page.textContent('#count'),/Finished 1/);
  await page.setInputFiles('#pdf',[{name:'<Study>.PDF',mimeType:'application/pdf',buffer:Buffer.from('%PDF-1.4')}]);
  await page.click('.dish');await page.click('#mark');
  assert.match(await page.textContent('#count'),/Finished 1/);
  await page.click('#mode');await page.click('#reset');
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:900});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.screenshot({path:'lab-'+width+'.png',fullPage:true});
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
