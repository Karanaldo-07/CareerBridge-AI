import { readFileSync, writeFileSync, readdirSync } from 'node:fs'
const packages = [
  'react',
  'react-dom',
  'scheduler',
  '@fontsource-variable/manrope',
  'lucide-react',
  'pdf-lib',
  '@pdf-lib/standard-fonts',
  '@pdf-lib/upng',
  'pako',
  'tslib',
]
const notices = packages.map((pkg) => {
  const root = 'node_modules/' + pkg + '/'
  const file = readdirSync(root).find((f) => /^(license|ofl)(\.|$)/i.test(f))
  if (!file) throw Error('Missing license ' + pkg)
  return (
    pkg +
    ' ' +
    JSON.parse(readFileSync(root + 'package.json')).version +
    '\n' +
    readFileSync(root + file, 'utf8')
  )
})
writeFileSync(process.argv[2] + '/notices.txt', notices.join('\n\n'))
