import {chromium} from 'playwright-core'
import {existsSync} from 'node:fs'
const chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
const browser=await chromium.launch({executablePath:existsSync(chrome)?chrome:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true})
try{
  const page=await browser.newPage()
  await page.goto(new URL('../docs/submission.html',import.meta.url).href)
  await page.emulateMedia({media:'print'})
  const gaps=await page.evaluate(()=>{
    if([...document.images].some(img=>!img.naturalWidth))throw Error('Missing screenshot')
    return [...document.querySelectorAll('footer')].map(f=>f.getBoundingClientRect().top-f.previousElementSibling.getBoundingClientRect().bottom)
  })
  console.log(gaps)
  if(gaps.some(g=>g<0))throw Error('Content overflow')
  await page.pdf({path:'../docs/CareerBridge-Submission.pdf',preferCSSPageSize:true,printBackground:true})
}finally{await browser.close()}
