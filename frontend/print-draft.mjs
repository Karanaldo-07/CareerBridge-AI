import { launch } from './browser.mjs'
const browser = await launch()
try {
  const page = await browser.newPage()
  await page.goto(new URL('../docs/submission.html', import.meta.url).href)
  await page.evaluate(() => document.fonts.ready)
  await page.emulateMedia({ media: 'print' })
  const gaps = await page.evaluate(() => {
    if ([...document.images].some((img) => !img.naturalWidth)) throw Error('Missing screenshot')
    return [...document.querySelectorAll('footer')].map(
      (f) => f.getBoundingClientRect().top - f.previousElementSibling.getBoundingClientRect().bottom,
    )
  })
  console.log(gaps)
  if (gaps.some((g) => g < 0)) throw Error('Content overflow')
  await page.pdf({
    path: '../docs/CareerBridge-Submission.pdf',
    preferCSSPageSize: true,
    printBackground: true,
  })
} finally {
  await browser.close()
}
