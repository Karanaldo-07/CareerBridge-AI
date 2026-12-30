import { Report } from './Report'
import { useState } from 'react'
import { api, Plan, Result, points } from './model'

export default function Planner({ result }: { result: Result }) {
  const base = result.baseline
  const missing = base.explanations.filter((g) => g.status === 'missing')
  const verify = base.explanations.filter((g) => g.status === 'unconfirmed')
  const [tasks, setTasks] = useState(() =>
    missing.map((g) => ({
      skill: g.options[0],
      hours: '',
      deliverable: '',
      gain: (70 * g.weight) / base.total_weight,
    })),
  )
  const [budget, setBudget] = useState(''),
    [plan, setPlan] = useState<Plan>()
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  function update(i: number, value: Partial<(typeof tasks)[number]>) {
    setPlan(undefined)
    setTasks(tasks.map((t, j) => (i === j ? { ...t, ...value } : t)))
  }
  async function submit() {
    setBusy(true)
    setError('')
    try {
      setPlan(
        await api<Plan>('/plan', {
          weekly_hours: Number(budget),
          tasks: tasks.map((t) => ({
            ...t,
            hours: Number(t.hours),
            mandatory: result.mandatory.includes(t.skill),
          })),
        }),
      )
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Please retry.')
    } finally {
      setBusy(false)
    }
  }
  return (
    <section className="panel">
      <h2>{base.role_title}</h2>
      {!!verify.length && (
        <p className="notice">
          Verify in your profile first · {verify.map((g) => g.options.join(' or ')).join(', ')}
        </p>
      )}
      {result.eligibility.checks
        .filter((c) => !c.rule.startsWith('skill:') && c.outcome !== 'met')
        .map((c) => (
          <p className="notice" key={c.rule}>
            {c.rule} · {c.outcome} — {c.reason}
          </p>
        ))}
      {!tasks.length ? (
        <p>
          No confirmed skill gaps to schedule. For alternative groups, confirm every option missing before
          selecting one to study.
        </p>
      ) : (
        <form
          onSubmit={(e) => {
            e.preventDefault()
            submit()
          }}
        >
          <fieldset disabled={busy}>
            <p>
              Use whole hours and a concrete practice goal. Gains assume full hybrid scoring. Study time
              cannot guarantee mastery.
            </p>
            {tasks.map((t, i) => (
              <div key={i} className="task">
                <b>
                  {result.mandatory.includes(t.skill) ? 'Required' : 'Practice'} · +{points(t.gain)}{' '}
                  potential points
                </b>
                <div className="pair">
                  <label>
                    Skill
                    <select
                      value={t.skill}
                      onChange={(e) => update(i, { skill: e.target.value, deliverable: '', hours: '' })}
                    >
                      {missing[i].options.map((s) => (
                        <option key={s}>{s}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Study hours
                    <input
                      required
                      type="number"
                      min="1"
                      max="1000"
                      value={t.hours}
                      onChange={(e) => update(i, { hours: e.target.value })}
                    />
                  </label>
                </div>
                <label>
                  Practice deliverable
                  <input
                    required
                    maxLength={400}
                    placeholder="e.g. Build a searchable product list"
                    value={t.deliverable}
                    onChange={(e) => update(i, { deliverable: e.target.value })}
                  />
                </label>
              </div>
            ))}
            <label>
              Weekly hours
              <input
                required
                type="number"
                min="1"
                max="168"
                value={budget}
                onChange={(e) => {
                  setBudget(e.target.value)
                  setPlan(undefined)
                }}
              />
            </label>
            <button className="primary">Generate plan</button>
          </fieldset>
        </form>
      )}
      {busy && <p role="status">Scheduling practice…</p>}
      {error && <p role="alert">{error}</p>}
      {plan && (
        <>
          <Report row={{ ...result, scenario: base, delta: 0 }} plan={plan} />
          {!!plan.ordered.length && <p role="status">Priority · {plan.ordered.join(' → ')}</p>}

          {plan.blocks.map((b, i) => (
            <div className="task" key={i}>
              <b>
                Week {b.week} · {b.skill} · {b.hours} h
              </b>
              <p>{b.deliverable}</p>
            </div>
          ))}
        </>
      )}
    </section>
  )
}
