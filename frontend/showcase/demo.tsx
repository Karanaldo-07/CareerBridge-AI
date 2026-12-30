import { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Route, ArrowRight, Check, RotateCcw, Code2, ChartColumn, Cloud } from 'lucide-react'
import '@fontsource-variable/manrope'
import '../style.css'
import Bridge from '../Bridge'
import { Compare } from '../Compare'
import { Report } from '../Report'
import { points, percent, Result } from '../model'
import cases from './cases.json'

const repo = 'https://github.com/Karanaldo-07/CareerBridge-AI'
const icons = [Code2, ChartColumn, Cloud]

function Demo() {
  const [index, choose] = useState(-1)
  const [path, select] = useState(0)
  const [added, simulate] = useState(false)
  const [budget, setBudget] = useState(3)
  const [planning, plan] = useState(false)
  const sample = cases[index]
  const row = sample?.rows[path] as Result
  const score = added ? row?.scenario : row?.baseline
  function start(i: number) {
    choose(i)
    select(0)
    simulate(false)
    plan(false)
    setBudget(3)
    window.scrollTo(0, 0)
  }
  return (
    <>
      <header>
        <div className="wrap bar demoBar">
          <button className="brand" onClick={() => start(-1)}>
            <span className="logo">
              <Route />
            </span>
            CareerBridge <em>AI</em>
          </button>
          <span className="privacy">
            <span /> Fictional profiles only
          </span>
          {sample ? (
            <button className="link" onClick={() => start(-1)}>
              Change profile
            </button>
          ) : (
            <a href={repo}>View on GitHub</a>
          )}
        </div>
      </header>
      <main className="wrap showcase">
        {!sample ? (
          <>
            <div className="hero">
              <Bridge />
              <div className="copy">
                <small>INTERACTIVE DEMO</small>
                <h1>
                  What could one
                  <br />
                  skill change<span>?</span>
                </h1>
                <p>
                  Explore 21 career paths, test a new skill and turn a gap into a weekly practice plan.
                </p>
              </div>
            </div>
            <h2 className="pick">Choose a sample profile</h2>
            <div className="examples">
              {cases.map((s, i) => {
                const Icon = icons[i]
                return (
                  <button key={s.label} className="panel example" onClick={() => start(i)}>
                    <span className="symbol">
                      <Icon />
                    </span>
                    <strong>{s.label}</strong>
                    <span>{s.education}</span>
                    <span className="chips">
                      {s.known.map((k) => (
                        <span key={k}>{k}</span>
                      ))}
                    </span>
                    <b>
                      Try {s.skill}
                      <ArrowRight size={18} />
                    </b>
                  </button>
                )
              })}
            </div>
            <p className="disclaimer">
              This walkthrough uses precomputed examples from the local app. Uploads and text entry are
              disabled. GitHub Pages serves these files and may log connection details.
            </p>
          </>
        ) : (
          <>
            <div className="title">
              <h1>{sample.label}</h1>
              <span className="pill">{sample.education}</span>
            </div>
            <div className="layout results">
              <aside className="panel">
                <h2>Profile evidence</h2>
                <p>{sample.summary}</p>
                <div className="chips">
                  {sample.known.map((s) => (
                    <span key={s}>{s}</span>
                  ))}
                </div>
                <p>
                  Confirmed gap · <b>{sample.skill}</b>
                </p>
                <details>
                  <summary>Fictional vacancy</summary>
                  <p>{sample.clause}</p>
                </details>
                <label>
                  Explore a path
                  <select
                    value={path}
                    onChange={(e) => {
                      select(Number(e.target.value))
                      plan(false)
                    }}
                  >
                    {sample.rows.map(({ baseline: b }, i) => (
                      <option key={b.role_code} value={i}>
                        {i === 0 ? 'Sample vacancy' : b.role_title} · {points(b.compatibility)}
                      </option>
                    ))}
                  </select>
                </label>
                <Compare rows={sample.rows} current={row} />
              </aside>
              <section className="panel">
                <h2>{path ? score.role_title : 'Sample vacancy'}</h2>
                {row.baseline.source ? (
                  <p>O*NET® reference · {row.baseline.source}. Practice targets are editorial.</p>
                ) : (
                  <p>{sample.clause}</p>
                )}
                <div className="stats">
                  <div>
                    Baseline fit<b>{points(row.baseline.compatibility)} / 100</b>
                    {percent(row.baseline.skill_coverage)} skills
                  </div>
                  <div aria-live="polite">
                    With {added ? sample.skill : 'current skills'}
                    <b>{points(score.compatibility)} / 100</b>+{points(added ? row.delta : 0)} points
                  </div>
                </div>
                <p>
                  Score = 70 × skill coverage + 30 × text overlap ({percent(score.text_similarity)}). This
                  measures alignment, not hiring probability.
                </p>
                <p className="notice">
                  {path
                    ? 'No mandatory rules for a coaching path.'
                    : sample.skill +
                      ' is required and still missing. Simulation leaves actual eligibility unchanged.'}
                </p>
                <div className="actions">
                  <button className="primary" onClick={() => simulate(!added)}>
                    {added ? (
                      <>
                        <RotateCcw size={18} /> Reset simulation
                      </>
                    ) : (
                      <>
                        Simulate {sample.skill}
                        <ArrowRight size={18} />
                      </>
                    )}
                  </button>
                  <button className="outline" onClick={() => plan(!planning)}>
                    {planning ? 'Hide plan' : 'Plan ' + sample.skill + ' practice'}
                  </button>
                </div>
                {planning && (
                  <div className="study">
                    <h3>Vacancy practice · {sample.skill}</h3>
                    <p>{sample.plans[0].blocks[0].deliverable}</p>
                    <label>
                      Weekly hours
                      <select value={budget} onChange={(e) => setBudget(Number(e.target.value))}>
                        {[1, 2, 3, 4, 5].map((v) => (
                          <option key={v}>{v}</option>
                        ))}
                      </select>
                    </label>
                    {sample.plans[budget - 1].blocks.map((block) => (
                      <p key={block.week}>
                        <Check size={15} /> Week {block.week} · {block.hours} h
                      </p>
                    ))}
                  </div>
                )}
                <h3>{added ? 'Simulated' : 'Baseline'} skill evidence</h3>
                {score.explanations.map((g) => (
                  <div className="group" key={g.options[0]}>
                    <div>
                      <b>{g.options.join(' or ')}</b>
                      <p>{g.rationale}</p>
                    </div>
                    <div>
                      <span className={'pill ' + g.status}>{g.status}</span> {g.earned_weight}/{g.weight}
                    </div>
                  </div>
                ))}
                <Report
                  key={index + '-' + path + '-' + added + '-' + planning + '-' + budget}
                  row={added ? row : { ...row, scenario: row.baseline, delta: 0 }}
                  plan={!path && planning ? sample.plans[budget - 1] : undefined}
                />
              </section>
            </div>
          </>
        )}
        <footer>
          CareerBridge AI · <a href={repo + '/blob/main/SECURITY_AND_PRIVACY.md'}>Privacy</a> ·{' '}
          <a href="./notices.txt">Third-party notices</a>
          <br />
          Adapted from the <a href="https://www.onetcenter.org/database.html">O*NET® 31.0 Database</a> by
          USDOL/ETA under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. We
          selected occupations and added practice targets. USDOL/ETA has not approved, endorsed or tested
          these changes. O*NET® is a USDOL/ETA trademark.
        </footer>
      </main>
    </>
  )
}
createRoot(document.getElementById('root')!).render(<Demo />)
