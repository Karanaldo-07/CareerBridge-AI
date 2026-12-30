import { regression } from './regression.mjs'
import { launch } from './browser.mjs'
import { spawn } from 'node:child_process'
import { mkdirSync } from 'node:fs'
import { resolve as absolute } from 'node:path'
import assert from 'node:assert/strict'
const browser = await launch()
const server = spawn(
  process.env.PYTHON_PATH ||
    absolute('..', process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python'),
  ['-m', 'uvicorn', 'backend.api:app', '--port', '0', '--no-access-log', '--no-use-colors'],
  { cwd: '..', windowsHide: true, stdio: ['ignore', 'ignore', 'pipe'] },
)
const dir = process.env.UPDATE_SCREENSHOTS === '1' ? '../docs/screenshots/' : 'coverage/screenshots/'
mkdirSync(dir, { recursive: true })
try {
  const url = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('Server timed out')), 90000)
    server.on('error', reject)
    server.on('exit', () => {
      clearTimeout(timer)
      reject(Error('Server exited'))
    })
    server.stderr.on('data', (buf) => {
      console.log(String(buf))
      const address = String(buf).match(/http:\/\/127\.0\.0\.1:\d+/)
      if (address) {
        clearTimeout(timer)
        resolve(address[0])
      }
    })
  })
  const p = await browser.newPage({ viewport: { width: 1280, height: 900 } })
  const sheet = await browser.newPage()
  await sheet.goto(new URL('../docs/Label-15.html', import.meta.url).href)
  assert.equal(await sheet.locator('section').count(), 15)
  assert.equal(await sheet.locator(':checked').count(), 0)
  sheet.once('dialog', (d) => d.dismiss())
  await sheet.locator('#save').click()
  assert.equal(await sheet.locator('#progress').innerText(), '0 / 15 complete')
  await sheet.evaluate(() => {
    for (const card of document.querySelectorAll('section')) {
      card.innerHTML =
        '<input type="checkbox" name="expected_skills" value="dummy" checked><input type="checkbox" name="acceptable_roles" value="dummy" checked>'
    }
  })
  const download = sheet.waitForEvent('download')
  await sheet.locator('#save').click()
  const file = await download
  assert.equal(file.suggestedFilename(), 'careerbridge-labels.json')
  assert.equal(await file.failure(), null)
  await file.delete()
  await sheet.close()
  p.setDefaultTimeout(8000)
  const errors = []
  p.on('pageerror', (e) => errors.push(e.message))
  p.on('response', (r) => {
    if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) errors.push(r.url())
  })
  const click = (name) => p.getByRole('button', { name }).first().click()
  const shot = async (name) => {
    await p.evaluate(() => document.fonts.ready)
    await p.evaluate(() => Promise.all(document.getAnimations().map((a) => a.finished.catch(() => {}))))
    await p.screenshot({ path: dir + name + '.png', fullPage: true })
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  try {
    await p.goto(url, { waitUntil: 'networkidle' })
    await shot('home')
    await p.setViewportSize({ width: 390, height: 844 })
    await shot('mobile')
    await p.setViewportSize({ width: 1280, height: 900 })
    await click('Try a sample')
    await p.getByLabel('Skills you confirm are missing').selectOption({ label: 'SQL' })
    await p.getByLabel('Include a job').check()
    await p
      .getByLabel('Job description', { exact: true })
      .fill('Develop interactive web interfaces and websites. JavaScript preferred. SQL required.')
    await click('Detect job skills')
    await p.getByText('Mark mandatory skills').waitFor()
    await p.locator('aside').getByRole('button', { name: 'SQL', exact: true }).last().click()
    await p.getByLabel('Copy the exact').fill('SQL required.')
    await shot('review')
    await click('Confirm & compare')
    await p.getByText('Eligibility · ineligible').waitFor()
    await shot('match')
    await p.getByText('Compare two paths').click()
    await p.getByLabel('Compare with').selectOption({ label: 'Frontend Developer' })
    await p.getByText('Frontend Developer ·', { exact: false }).last().waitFor()
    await p.getByText('Compare two paths').click()
    const [report] = await Promise.all([p.waitForEvent('download'), click('Download assessment')])
    assert.equal(await report.failure(), null)
    await click('Simulate a change')
    await click('SQL')
    await p.getByText('+35.0 points', { exact: false }).waitFor()
    await shot('simulation')
    await click('Reset')
    await p.getByText('+0.0 points', { exact: false }).waitFor()
    await click('Plan from baseline')
    await p.getByLabel('Study hours').fill('5')
    await p
      .getByLabel('Practice deliverable')
      .fill('Write and test a query joining orders and customers.')
    await p.getByLabel('Weekly hours').fill('3')
    await click('Generate plan')
    await p.getByText('Week 1 · SQL · 3 h', { exact: true }).waitFor()
    await p.getByText('Week 2 · SQL · 2 h', { exact: true }).waitFor()
    assert.equal(
      await p
        .locator('.task b')
        .filter({ hasText: /^Week / })
        .count(),
      2,
    )
    await shot('roadmap')
    await click('Evaluation')
    await p.getByText('Model evaluation').waitFor()
    await shot('evaluation')
    await click('Workspace')
    await p.getByText('Week 2 · SQL · 2 h', { exact: true }).waitFor()
    await click('Clear session')
    await click('Paste text')
    await p.getByLabel('Resume text').fill('Skills: Python')
    await p.locator('section').getByRole('button', { name: 'Review profile' }).click()
    await p.getByText('Confirm your evidence').waitFor()
    await click('Confirm & compare')
    await p.getByText('Partial evidence.', { exact: false }).waitFor()
    assert.deepEqual(errors, [])
    await p.close()
    await regression(browser, url)
    console.log('Smoke passed')
  } catch (e) {
    console.log(errors)
    throw e
  }
} finally {
  server.kill()
  await browser.close()
}
