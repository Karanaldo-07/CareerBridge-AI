import { useState } from 'react'
import { Download } from 'lucide-react'
import { Result, Plan, percent, points } from './model'

function save(blob: Blob, name: string) {
  const href = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = href
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(href), 30000)
}

async function assessment(row: Result, plan?: Plan) {
  const { PDFDocument, StandardFonts, rgb } = await import('pdf-lib')
  const doc = await PDFDocument.create()
  const regular = await doc.embedFont(StandardFonts.Helvetica)
  const bold = await doc.embedFont(StandardFonts.HelveticaBold)
  const ink = rgb(0.09, 0.12, 0.24),
    accent = rgb(0.29, 0.23, 0.76)
  const b = row.baseline
  doc.setTitle('CareerBridge AI | Career assessment')
  let page = doc.addPage([595, 842]),
    y = 792
  function line(content: string, size = 11, heading = false) {
    const font = heading ? bold : regular
    const draw = (s: string) => {
      if (y < 66) {
        page = doc.addPage([595, 842])
        y = 792
      }
      page.drawText(s, { x: 44, y, size, color: heading ? accent : ink, font })
      y -= size + 9
    }
    let buffer = ''
    for (const word of content.split(' ')) {
      const next = (buffer + ' ' + word).trim()
      if (font.widthOfTextAtSize(next, size) > 500) {
        draw(buffer)
        buffer = word
      } else buffer = next
    }
    draw(buffer)
  }
  line('CAREERBRIDGE AI    /    CAREER ASSESSMENT', 12, true)
  y -= 14
  line(b.role_title, 25, true)
  line('Alignment is a coaching estimate. It cannot predict hiring decisions.')
  y -= 12
  line(
    'Baseline   ' + (b.compatibility == null ? 'Partial evidence' : points(b.compatibility) + ' / 100'),
    16,
    true,
  )
  line(
    'Skill coverage   ' +
      percent(b.skill_coverage) +
      '     |     Text overlap   ' +
      percent(b.text_similarity),
  )
  line('Full scores use 70 points for reviewed skills and 30 for shared terms.')
  line('Eligibility under confirmed rules   /   ' + row.eligibility.status.replaceAll('_', ' '))
  for (const check of row.eligibility.checks) line(check.rule + '   /   ' + check.outcome)
  y -= 10
  line('Evidence and gaps', 15, true)
  for (const g of b.explanations)
    line(
      g.options.join(' or ') +
        '    /    ' +
        g.status +
        '    /    ' +
        g.earned_weight +
        ' of ' +
        g.weight +
        ' weight',
    )
  const improved = row.scenario.explanations.flatMap((g, i) =>
    g.earned_weight > b.explanations[i].earned_weight ? g.matched_skills : [],
  )
  if (improved.length)
    line(
      'What if you added ' +
        improved.join(', ') +
        '?   ' +
        (row.delta == null ? 'Partial score' : '+' + points(row.delta) + ' points') +
        '. Actual eligibility stays unchanged.',
    )
  y -= 10
  line('Practice priorities', 15, true)
  if (plan)
    for (const name of plan.ordered) {
      const slots = plan.blocks.filter((block) => block.skill === name)
      line(
        name +
          '   /   ' +
          slots.reduce((sum, a) => sum + a.hours, 0) +
          ' hours   /   Weeks ' +
          slots[0].week +
          ' to ' +
          slots.at(-1)!.week,
      )
    }
  else
    line(
      'Verify unconfirmed skills first. Plan work for confirmed gaps, starting with mandatory items. Keep a project or test result as evidence.',
    )
  line('This export omits personal text, job excerpts and free-form goals for privacy.')
  if (b.source) line('Occupation reference: ' + b.source)
  line(
    'Adapted from O*NET® 31.0, USDOL/ETA. CC BY 4.0. CareerBridge selected occupations and added practice targets. No endorsement or testing by USDOL/ETA. www.onetcenter.org/database.html | creativecommons.org/licenses/by/4.0/',
    9,
  )
  for (const [i, p] of doc.getPages().entries())
    p.drawText('CareerBridge AI     /     ' + (i + 1), {
      x: 44,
      y: 32,
      size: 9,
      font: regular,
      color: accent,
    })
  save(
    new Blob([new Uint8Array(await doc.save())], { type: 'application/pdf' }),
    'CareerBridge-assessment.pdf',
  )
}
export function Report({ row, plan }: { row: Result; plan?: Plan }) {
  const [status, setStatus] = useState('')
  return (
    <div className="report">
      <button
        type="button"
        className="outline"
        disabled={status === 'Preparing PDF…'}
        onClick={async () => {
          setStatus('Preparing PDF…')
          try {
            await assessment(row, plan)
            setStatus('PDF ready. Check your downloads.')
          } catch {
            setStatus('PDF unavailable. Reload and try again.')
          }
        }}
      >
        <Download size={17} /> Download assessment PDF
      </button>
      {status && <p role="status">{status}</p>}
      <details>
        <summary>Give feedback</summary>
        <p>Download an anonymous response to share with your facilitator. Nothing is submitted online.</p>
        <div className="actions">
          {['Helpful', 'Unclear score', 'Missing skill'].map((value) => (
            <button
              type="button"
              className="link"
              key={value}
              onClick={() =>
                save(
                  new Blob(['CareerBridge AI | ' + row.baseline.role_title + ' | ' + value], {
                    type: 'text/plain',
                  }),
                  'CareerBridge-feedback.txt',
                )
              }
            >
              {value}
            </button>
          ))}
        </div>
      </details>
    </div>
  )
}
