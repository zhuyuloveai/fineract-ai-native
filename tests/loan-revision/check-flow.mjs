import {chromium} from '../../fineract-backoffice-ui/node_modules/playwright/index.mjs';
import assert from 'node:assert/strict';
assert(process.env.FINERACT_DEMO_USER && process.env.FINERACT_DEMO_PASSWORD, '请设置演示环境账号和口令');
const baseURL='http://127.0.0.1:8080';
const browser=await chromium.launch({channel:'chrome',headless:true});
const page=await browser.newPage({baseURL,viewport:{width:1420,height:950},locale:'en-US'});
const getButton=name=>page.getByRole('button',{name,exact:true});
const times=[];
page.setDefaultTimeout(12000);
page.on('response',res=>{
  if(!res.url().startsWith(baseURL+'/api/'))return;
  const t=res.request().timing();
  if(t.responseStart>=0) times.push(Math.round(t.responseStart));
  if(res.request().method()!=='GET'||!res.ok())console.log('API',res.status(),res.request().method(),new URL(res.url()).pathname);
});
const log=async()=>console.log((await page.locator('body').innerText()).slice(-730));
const state=async text=>{await page.getByText(text,{exact:true}).first().waitFor({state:'visible'});console.log(text,page.url())};
const visit=async id=>{await page.goto('/loans/view/'+id);await page.getByText('个人消费贷 · 六期体验',{exact:false}).first().waitFor({state:'visible'})};
const revise=async()=>{
  await getButton('Actions').click();
  await page.locator('ion-popover ion-item').filter({hasText:'Revise Approved Amount'}).click();
  const dialog=page.locator('app-loan-approved-amount-dialog');
  await dialog.waitFor({state:'visible'});
  return dialog;
};
try{
  await page.goto('/login');
  await page.locator('#username').waitFor();
  console.log('languages',await page.locator('.lang-selector option').allTextContents());
  assert.equal(await page.locator('#serverUrl').inputValue(),'/api/v1');
  await page.locator('#tenantId').fill('default');
  await page.locator('#username').fill(process.env.FINERACT_DEMO_USER);
  await page.locator('#password').fill(process.env.FINERACT_DEMO_PASSWORD);
  await getButton('Sign In').click();
  await page.locator('#app-navigation').waitFor({state:'visible'});
  console.log('Logged in',page.url());
  if(process.argv.includes('write')){
    await visit(4);
    await state('Submitted and pending approval');
    await getButton('Approve').click();
    await page.waitForURL('**/action/approve');
    await getButton('Save').click();
    await state('Approved');
    await getButton('Disburse').click();
    await page.waitForURL('**/transactions/disburse');
    await getButton('Save').click();
    await page.waitForURL('**/loans/view/4');
    await state('Active');
    await visit(5);
    await state('Active');
    const d=await revise();
    assert.match(await d.innerText(),/1,?000/);
    await d.getByTestId('loan-approved-amount-input').fill('900');
    const saved=page.waitForResponse(r=>r.url().includes('/loans/5/approved-amount')&&r.request().method()==='PUT');
    await getButton('Confirm').click();
    assert.ok((await saved).ok());
    await page.reload();
    await state('Active');
    const updated=await revise();
    assert.match(await updated.innerText(),/900/);
    console.log('reloaded after revision',await updated.innerText());
  }
  for(const id of [1,2,3]){
    await visit(id);
    await state(id===1?'Submitted and pending approval':'Active');
    if(id===1)await getButton('Approve').waitFor();
    if(id===2)console.log('loan 2 dialog',await (await revise()).innerText());
    if(id===3)await log();
  }
  times.sort((a,b)=>a-b);
  console.log('API start of response ms, count / p50 / p95',times.length,times[Math.floor(times.length*.5)],times[Math.floor(times.length*.95)]);
}catch(err){console.log('browser check failed at',page.url());await log();throw err}
finally{await browser.close()}
