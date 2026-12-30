import assert from 'node:assert/strict'
import { launch } from './browser.mjs'
import { preview } from 'vite'
import { AxeBuilder } from '@axe-core/playwright'
import { readFileSync, mkdirSync } from 'node:fs'
const remote = process.env.DEMO_URL
const server = remote
  ? null
  : await preview({ build: { outDir: 'public-demo' }, preview: { host: '127.0.0.1', port: 4164 } })
const url = remote || server.resolvedUrls.local[0]
const dir = process.env.CAPTURE
if (dir) mkdirSync(dir, { recursive: true })
const browser = await launch()
let scans = 0
try {
  for (const width of [1440, 768, 390, 320]) {
    const context = await browser.newContext({ viewport: { width, height: 900 } })
    const p = await context.newPage()
    p.setDefaultTimeout(remote ? 20000 : 8000)
    const errors = []
    p.on('pageerror', (e) => errors.push(e.message))
    p.on('request', (r) => {
      if (r.method() !== 'GET' || !r.url().startsWith(url)) errors.push(r.method() + ' ' + r.url())
    })
    p.on('response', (r) => {
      if (r.status() >= 400) errors.push(r.status() + ' ' + r.url())
    })
    const click = (name) => p.getByRole('button', { name }).first().click()
    async function inspect(name) {
      await p.evaluate(() => document.fonts.ready)
      if (dir) await p.screenshot({ path: dir + '/' + name + width + '.png', fullPage: true })
      assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name + width)
      assert.equal(await p.locator('input,textarea,form').count(), 0)
      const result = await new AxeBuilder({ page: p })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
        .analyze()
      scans++
      for (const v of result.violations) errors.push([name, width, v.id, v.nodes.map((n) => n.target)])
    }
    await p.goto(url)
    await p.getByText('Choose a sample profile').waitFor()
    await inspect('home')
    for (const skill of width === 1440 ? ['SQL', 'DAX', 'Kubernetes'] : ['SQL']) {
      await click('Try ' + skill)
      assert.match(await p.locator('.stats b').first().innerText(), /^\d+\.\d \/ 100$/)
      assert.equal(await p.locator('select').first().locator('option').count(), 22)
      await p.getByText('Fictional vacancy', { exact: true }).click()
      await p.getByText('Compare two paths').click()
      await p.getByLabel('Compare with').selectOption({ label: 'Data Analyst' })
      await p.getByText('Compare two paths').click()
      if (width === 1440)
        for (let i = 1; i < 22; i++) {
          await p.getByLabel('Explore a path').selectOption(String(i))
          await p.getByText('O*NET® reference', { exact: false }).waitFor()
        }
      await p.getByLabel('Explore a path').selectOption('0')
      await click('Simulate')
      await p.getByText('+35.0 points', { exact: false }).waitFor()
      await click('Plan ' + skill)
      await p.getByText('Week 2 · 2 h', { exact: false }).waitFor()
      await p.getByLabel('Weekly hours').selectOption('2')
      await p.getByText('Week 3 · 1 h', { exact: false }).waitFor()
      if (skill === 'SQL') await inspect('result')
      const download = async (name) => {
        const [d] = await Promise.all([p.waitForEvent('download'), click(name)])
        assert.equal(await d.failure(), null)
        return d
      }
      const pdf = await download('Download assessment')
      assert.equal(
        readFileSync(await pdf.path())
          .subarray(0, 4)
          .toString(),
        '%PDF',
      )
      if (dir && width === 1440 && skill === 'SQL') await pdf.saveAs(dir + '/assessment.pdf')
      await p.getByText('Give feedback').click()
      const feedback = await download('Helpful')
      assert.equal(
        readFileSync(await feedback.path(), 'utf8'),
        'CareerBridge AI | Your vacancy | Helpful',
      )
      await click('Hide plan')
      await click('Reset simulation')
      await p.getByText('+0.0 points', { exact: false }).waitFor()
      await click('Change profile')
    }
    assert.deepEqual(errors, [])
    await context.close()
    console.log('Verified', width)
  }
  console.log('Demo passed', scans, 'axe scans', url)
} finally {
  await browser.close()
  await server?.close()
}

