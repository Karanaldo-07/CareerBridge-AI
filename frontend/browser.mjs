import { chromium } from 'playwright-core'
import { existsSync } from 'node:fs'

export function launch() {
  const executablePath =
    process.env.CHROME_PATH ||
    [
      chromium.executablePath(),
      'C:/Program Files/Google/Chrome/Application/chrome.exe',
      'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
      '/usr/bin/google-chrome',
      '/usr/bin/chromium',
    ].find((path) => existsSync(path))
  if (!executablePath) throw Error('Set CHROME_PATH to a local Chrome, Chromium or Edge executable.')
  return chromium.launch({ executablePath, headless: true })
}
