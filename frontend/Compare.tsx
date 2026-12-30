import { useState } from 'react'
import { Result, percent, points } from './model'
export function Compare({ rows, current }: { rows: Result[]; current: Result }) {
  const [code, setCode] = useState('')
  const choices = rows.map((r) => r.baseline).filter((r) => r.role_code !== current.baseline.role_code)
  const second = choices.find((r) => r.role_code === code) ?? choices[0]
  if (!second) return null
  return (
    <details className="compare">
      <summary>Compare two paths</summary>
      <label>
        Compare with
        <select value={second.role_code} onChange={(e) => setCode(e.target.value)}>
          {choices.map((r) => (
            <option key={r.role_code} value={r.role_code}>
              {r.role_title}
            </option>
          ))}
        </select>
      </label>
      {[current.baseline, second].map((r) => (
        <div className="comparison" key={r.role_code}>
          <b>
            {r.role_title} · {r.compatibility === null ? 'Partial' : points(r.compatibility) + ' / 100'}
          </b>
          <progress aria-label={r.role_title + ' skill coverage'} value={r.skill_coverage ?? 0} max={1} />
          {percent(r.skill_coverage)} skills
          <progress aria-label={r.role_title + ' text overlap'} value={r.text_similarity ?? 0} max={1} />
          {percent(r.text_similarity)} text
          <p>
            Confirmed gaps ·{' '}
            {r.explanations
              .filter((g) => g.status === 'missing')
              .map((g) => g.options.join(' or '))
              .join(', ') || 'None'}
          </p>
        </div>
      ))}
    </details>
  )
}
