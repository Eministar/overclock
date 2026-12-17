import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {readFileSync,mkdirSync} from 'node:fs'
mkdirSync('../target',{recursive:true})
const rows=JSON.parse(readFileSync('public/data/results.json'))
const browser=await chromium.launch({channel:'msedge'})
try {
 for(const [width,locale] of [[360,'de-AT'],[768,'fr-FR'],[1440,'en-US']]){
  const p=await browser.newPage({viewport:{width,height:900},locale,reducedMotion:width===768?'reduce':'no-preference'})
  p.setDefaultTimeout(5000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  p.on('response',r=>{if(r.status()>=400)errors.push(r.url())})
  await p.goto('http://127.0.0.1:4173/')
  await p.waitForSelector('.bar')
  const lang=locale.startsWith('de')?'de':'en'
  assert.equal(await p.locator('html').getAttribute('lang'),lang)
  await p.waitForTimeout(1000)
  await p.screenshot({path:'../target/one'+width+'.png'})
  await p.selectOption('#lang',lang==='de'?'en':'de')
  await p.reload()
  await p.waitForSelector('.bar')
  assert.notEqual(await p.locator('html').getAttribute('lang'),lang)
  await p.selectOption('#lang','auto')
  assert.equal(await p.locator('html').getAttribute('lang'),lang)
  if(width===768)assert.equal(await p.evaluate(()=>document.getAnimations().length),0)
  for(const id of ['overview','technology','comparison','roadmap','docs','benchmarks']){
   if(width<941)await p.locator('#menu').click()
   await p.locator('nav a[href="#'+id+'"]').click()
   assert(p.url().endsWith('#'+id))
  }
  await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true))
  await p.selectOption('#series','ESX · 3600')
  assert.equal(await p.locator('#measurements tr').count(),12)
  assert.equal(await p.locator('#measurements tr').nth(7).locator('.bad').count(),1)
  await p.locator('#latest').screenshot({path:'../target/table'+width+'.png'})
  await p.locator('#measurements tr').nth(7).locator('a').click()
  assert.equal(await p.locator('#metric').inputValue(),'17')
  for(const [idx,r] of rows.entries()){
   await p.selectOption('#group',r.group)
   await p.selectOption('#metric',String(idx))
   assert.equal(await p.locator('#latest tr.selected').count(),1)
   assert(await p.locator('.results').evaluate(x=>x.scrollWidth<=x.clientWidth),r.title)
   const bars=await p.locator('.bar i').evaluateAll(all=>all.map(x=>parseFloat(x.style.width)))
   for(const [i,n] of [r.reference,r.candidate].entries())assert(Math.abs(bars[i]-100*n/Math.max(.001,r.reference,r.candidate))<.001)
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),r.title)
  }
  assert.deepEqual(errors,[])
  console.log(width,lang,rows.length,'metrics OK')
  await p.close()
 }
}finally{await browser.close()}
