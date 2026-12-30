import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  ArrowRight,
  ChartNoAxesColumn,
  Check,
  ChevronRight,
  FileText,
  FileUp,
  FlaskConical,
  Map,
  Route,
  ShieldCheck,
  Sparkles,
  Text,
  UploadCloud,
  X,
  RotateCcw,
} from 'lucide-react'
import '@fontsource-variable/manrope'
import './style.css'
import Bridge from './Bridge'
import { api, demo, Draft, Result, months, list, toggle, Score, percent, points, Metrics } from './model'
import { Report } from './Report'
import { Compare } from './Compare'
import Planner from './Planner'

function Tags({
  items,
  selected,
  change,
}: {
  items: string[]
  selected: string[]
  change: (s: string[]) => void
}) {
  return (
    <div className="tags">
      {items.map((s) => (
        <button
          key={s}
          type="button"
          aria-pressed={selected.includes(s)}
          onClick={() => change(toggle(selected, s))}
        >
          {selected.includes(s) && <Check size={14} />}
          {s}
        </button>
      ))}
    </div>
  )
}

function SkillPicker({
  vocab,
  items,
  change,
  label,
}: {
  vocab: string[]
  items: string[]
  change: (s: string[]) => void
  label: string
}) {
  return (
    <div className="field">
      <b>{label}</b>
      <div className="tags">
        {items.map((s) => (
          <button
            type="button"
            key={s}
            aria-label={'Remove ' + s}
            aria-pressed="true"
            onClick={() => change(toggle(items, s))}
          >
            {s}
            <X size={14} />
          </button>
        ))}
        <select aria-label={label} value="" onChange={(e) => change([...items, e.target.value])}>
          <option disabled value="">
            + Add skill
          </option>
          {vocab
            .filter((s) => !items.includes(s))
            .map((s) => (
              <option key={s}>{s}</option>
            ))}
        </select>
      </div>
    </div>
  )
}

function Evidence({ draft }: { draft: Draft }) {
  const text = Array.from(draft.text)
  return (
    <details>
      <summary>Source evidence · {draft.mentions.length} skill mentions</summary>
      {draft.mentions.slice(0, 100).map((m) => (
        <p key={m.start}>
          …{text.slice(Math.max(0, m.start - 24), m.start).join('')}
          <mark>{m.text}</mark>
          {text.slice(m.end, m.end + 24).join('')}…
        </p>
      ))}
      {draft.mentions.length > 100 && (
        <p>Showing the first 100 mentions. Review the full text for the rest.</p>
      )}
      {Object.values(draft.evidence)
        .flat()
        .map((s, i) => (
          <p key={'fact-' + i}>{s}</p>
        ))}
    </details>
  )
}

function ScoreLabel({ s }: { s: Score }) {
  if (s.compatibility !== null)
    return (
      <>
        <strong>{points(s.compatibility)}</strong> / 100
      </>
    )
  return (
    <>
      {s.mode === 'skills_only'
        ? percent(s.skill_coverage) + ' skills'
        : s.mode === 'text_only'
          ? percent(s.text_similarity) + ' text'
          : 'Unavailable'}
    </>
  )
}
function Evaluation({ m }: { m: Metrics }) {
  return (
    <section className="panel">
      <h1>Model evaluation</h1>
      {!m.samples ? (
        <>
          <h2>Not evaluated</h2>
          <p>
            No independently labeled examples are available. Software tests check behavior, not matching
            accuracy.
          </p>
        </>
      ) : (
        <>
          <h2>{m.source ?? 'Offline evaluation'}</h2>
          {m.source && (
            <p>
              Recorded benchmark on fictional examples. Ranking uses manually reviewed skills. Extraction
              is measured separately. Results cannot establish real-world accuracy.
            </p>
          )}
          <p>
            {m.samples} labeled examples · Median ranking time {points(m.median_ms)} ms{' '}
            {m.mean_ms != null && <>· Mean {points(m.mean_ms)} ms</>} · {m.cpu}
          </p>
          <p>{m.version} · One ranking run per example</p>
          <h2>Top choice agreement</h2>
          {Object.entries(m.top1).map(([name, v]) => (
            <p key={name}>
              {name.replaceAll('_', ' ')} · {v.hits}/{v.count} ·{' '}
              {v.count ? percent(v.hits / v.count) : 'Unavailable'}
            </p>
          ))}
          <h2>Skill extraction</h2>
          <p>
            Precision {percent(m.precision)} · Recall {percent(m.recall)} · F1 {percent(m.f1)}
          </p>
        </>
      )}
      <p>
        Hybrid matching uses 70 points for confirmed skills and 30 for word overlap. Only fully comparable
        cases count toward top choice agreement. This historical benchmark covers the original three
        occupations. See the readiness report for the separate 21-path study.
      </p>
    </section>
  )
}

function App() {
  const [step, setStep] = useState(0),
    [mode, setMode] = useState('pdf'),
    [raw, setRaw] = useState('')
  const [vocabFailed, setVocabFailed] = useState(false)
  const [vocab, setVocab] = useState<string[]>([]),
    [draft, setDraft] = useState<Draft>(),
    [sample, setSample] = useState(false)
  const [known, setKnown] = useState<string[]>([]),
    [absent, setAbsent] = useState<string[]>([]),
    [none, setNone] = useState(false)
  const [edu, setEdu] = useState(''),
    [noEdu, setNoEdu] = useState(false),
    [exp, setExp] = useState(''),
    [work, setWork] = useState('')
  const [jd, setJd] = useState(''),
    [job, setJob] = useState<Draft>(),
    [targets, setTargets] = useState<string[]>([]),
    [must, setMust] = useState<string[]>([])
  const [min, setMin] = useState(''),
    [degrees, setDegrees] = useState(''),
    [quote, setQuote] = useState(''),
    [jobOpen, setJobOpen] = useState(false)
  const [results, setResults] = useState<Result[]>([]),
    [selected, setSelected] = useState(''),
    [added, setAdded] = useState<string[]>([])
  const [filter, setFilter] = useState('')
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [metrics, setMetrics] = useState<Metrics>()
  const current = results.find((r) => r.baseline.role_code === selected) ?? results[0]
  const steps = ['Resume', 'Review profile', 'Career matches', 'What-if', 'Roadmap']
  function go(i: number) {
    setStep(i)
    setMetrics(undefined)
    setError('')
    window.scrollTo(0, 0)
  }
  async function run(fn: () => Promise<void>) {
    if (busy) return
    setBusy(true)
    setError('')
    try {
      await fn()
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Please try again.')
      window.scrollTo(0, 0)
    } finally {
      setBusy(false)
    }
  }
  async function loadSkills() {
    try {
      setVocab(await api<string[]>('/skills'))
      setVocabFailed(false)
    } catch {
      setVocabFailed(true)
    }
  }
  useEffect(() => {
    void loadSkills()
  }, [])
  useEffect(() => {
    document.querySelector<HTMLElement>('main')?.focus({ preventScroll: true })
  }, [step, metrics])
  function parse(input: string | File, example = false) {
    run(async () => {
      if (input instanceof File && input.size > 5 * 1024 * 1024)
        throw Error('Choose a PDF up to 5 MiB or paste plain text.')
      const d = await api<Draft>('/parse', input)
      setDraft(d)
      setKnown((d.technical_skills ?? []).filter((s) => !d.review_skills.includes(s)))
      setAbsent([])
      setNone(false)
      setNoEdu(false)
      setEdu(d.education?.join(', ') ?? '')
      setExp(String(d.experience_months ?? ''))
      setWork(
        d.text
          .split(/\r?\n/)
          .filter((line) => /^\s*(project|summary|work summary)\s*:/i.test(line))
          .join('\n'),
      )
      setTargets([])
      setMust([])
      setDegrees('')
      setMin('')
      setJobOpen(false)
      setJob(undefined)
      setJd('')
      setQuote('')
      setRaw('')
      setResults([])
      setAdded([])
      setSample(example)
      setSelected('')
      go(1)
    })
  }
  function detectJob() {
    run(async () => {
      const d = await api<Draft>('/parse', jd)
      setJob(d)
      setTargets((d.technical_skills ?? []).filter((s) => !d.requirement_hints.excluded.includes(s)))
      setMust([])
      setMin('')
      setDegrees('')
      setQuote('')
    })
  }
  function analyze(extra: string[], enter = false) {
    run(async () => {
      if (jobOpen && !jd.trim())
        throw Error('Paste a job description or turn off the vacancy comparison.')
      if (jobOpen && !job) throw Error('Detect skills in the edited job text before comparing.')
      const rows = await api<Result[]>('/analyze', {
        expanded: true,
        candidate: {
          technical_skills: known.length || none ? known : null,
          confirmed_missing_skills: absent,
          education: noEdu ? [] : list(edu).length ? list(edu) : null,
          experience_months: months(exp),
        },
        experience_text: work,
        additions: extra,
        job:
          jobOpen && job
            ? {
                text: jd,
                skills: targets,
                mandatory: must,
                minimum_months: months(min),
                qualifications: list(degrees),
                excerpt: quote,
              }
            : null,
      })
      setResults(rows)
      setAdded(extra)
      if (enter) {
        setFilter('')
        setSelected(jobOpen && job ? 'job' : rows[0].baseline.role_code)
        go(2)
      }
    })
  }
  const baseline = current?.baseline,
    scenario = current?.scenario
  const status = (s: string) => s.replaceAll('_', ' ')
  return (
    <>
      <header>
        <div className="wrap bar">
          <button disabled={busy} className="brand" onClick={() => go(0)}>
            <span className="logo">
              <Route size={23} />
            </span>
            CareerBridge <em>AI</em>
          </button>
          <nav>
            <button
              disabled={busy}
              aria-pressed={!metrics}
              className={!metrics ? 'active' : ''}
              onClick={() => go(step)}
            >
              Workspace
            </button>
            <button
              disabled={busy}
              aria-pressed={!!metrics}
              className={metrics ? 'active' : ''}
              onClick={() =>
                run(async () => {
                  setMetrics(await api<Metrics>('/evaluation'))
                  window.scrollTo(0, 0)
                })
              }
            >
              <ChartNoAxesColumn size={17} />
              Evaluation
            </button>
          </nav>
          <span className="privacy">
            <span /> Local only
          </span>
          {(draft || raw) && (
            <button className="link" onClick={() => location.reload()}>
              Clear session
            </button>
          )}
        </div>
      </header>
      <main className="wrap" tabIndex={-1}>
        {vocabFailed && (
          <div role="alert" className="error">
            Skill choices unavailable. Check the local server.{' '}
            <button className="link" onClick={loadSkills}>
              Retry skills
            </button>
          </div>
        )}
        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}
        {busy && (
          <div className="loading" role="status">
            Working locally…
          </div>
        )}
        {metrics && <Evaluation m={metrics} />}
        <div hidden={!!metrics}>
          {step === 0 ? (
            <div className="hero">
              <Bridge />
              <div className="copy">
                <small>CAREER INTELLIGENCE</small>
                <h1>
                  Where can your skills
                  <br />
                  take you<span>?</span>
                </h1>
                <p>
                  Compare career paths, see what’s missing and explore the impact of learning a new skill.
                </p>
              </div>
            </div>
          ) : (
            <div className="title">
              <h1>
                {
                  ['', 'Review your profile', 'Career matches', 'What-if simulator', 'Learning roadmap'][
                    step
                  ]
                }
              </h1>
              {sample && <span className="pill">Sample profile</span>}
            </div>
          )}
          <div className="steps">
            {steps.map((s, i) => (
              <React.Fragment key={s}>
                {i > 0 && <i />}
                <button
                  aria-current={i === step ? 'step' : undefined}
                  disabled={busy || (i === 1 && !draft) || (i >= 2 && (!results.length || step < 2))}
                  className={i === step ? 'now' : i < step ? 'done' : ''}
                  onClick={() => go(i)}
                >
                  <span>{i < step ? <Check size={15} /> : i + 1}</span>
                  {s}
                </button>
              </React.Fragment>
            ))}
          </div>
          <fieldset disabled={busy}>
            {step === 0 && (
              <div className="layout start">
                <section className="panel">
                  <h2>Add your resume</h2>
                  <div className="switch">
                    <button
                      aria-pressed={mode === 'pdf'}
                      className={mode === 'pdf' ? 'on' : ''}
                      onClick={() => setMode('pdf')}
                    >
                      <FileUp />
                      Upload PDF
                    </button>
                    <button
                      aria-pressed={mode === 'text'}
                      className={mode === 'text' ? 'on' : ''}
                      onClick={() => setMode('text')}
                    >
                      <Text />
                      Paste text
                    </button>
                  </div>
                  {mode === 'pdf' ? (
                    <label
                      className="drop"
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={(e) => {
                        e.preventDefault()
                        if (e.dataTransfer.files[0]) parse(e.dataTransfer.files[0])
                      }}
                    >
                      <UploadCloud size={33} />
                      <b>Drop your resume here</b>
                      <span>Text PDF · up to 5 MiB and 10 pages</span>
                      <span className="primary">Browse files</span>
                      <input
                        type="file"
                        aria-label="Resume PDF"
                        accept=".pdf"
                        onChange={(e) => {
                          if (e.target.files?.[0]) parse(e.target.files[0])
                          e.target.value = ''
                        }}
                      />
                    </label>
                  ) : (
                    <>
                      <textarea
                        rows={7}
                        aria-label="Resume text"
                        placeholder="Paste your resume text here…"
                        value={raw}
                        maxLength={50000}
                        onChange={(e) => setRaw(e.target.value)}
                      />
                      <button className="primary" disabled={!raw.trim()} onClick={() => parse(raw)}>
                        Review profile <ArrowRight />
                      </button>
                    </>
                  )}
                  <p className="note">
                    <ShieldCheck size={17} />
                    Use trusted files only. Resumes stay in this local session.
                  </p>
                </section>
                <aside className="panel">
                  <h2>What you’ll discover</h2>
                  {[
                    [ChartNoAxesColumn, 'Career fit', 'Explore 21 career paths and compare a vacancy.'],
                    [
                      FlaskConical,
                      'What-if simulator',
                      'Try a new skill and see how your score changes.',
                    ],
                    [Map, 'Study plan', 'Choose practice tasks and a weekly budget.'],
                  ].map(([Icon, title, detail]: any) => (
                    <div className="feature" key={title}>
                      <span>
                        <Icon size={21} />
                      </span>
                      <div>
                        <b>{title}</b>
                        <p>{detail}</p>
                      </div>
                    </div>
                  ))}
                  <button className="sample" onClick={() => parse(demo, true)}>
                    <Sparkles />
                    Try a sample resume <ChevronRight />
                  </button>
                </aside>
              </div>
            )}
            {step === 1 && draft && (
              <div className="layout">
                <section className="panel">
                  <h2>Confirm your evidence</h2>
                  {draft.warnings.map((w) => (
                    <p className="notice" key={w}>
                      {w}
                    </p>
                  ))}
                  <Evidence draft={draft} />
                  {draft.certifications.length > 0 && (
                    <p className="notice">
                      Credential or exam mentions · {draft.certifications.join(', ')}. Verify completion
                      and validity separately. No credit is inferred.
                    </p>
                  )}
                  {!!draft.review_skills.length && (
                    <p className="notice">
                      Review before adding · {draft.review_skills.join(', ')}. These mentions may refer to
                      missing or planned skills.
                    </p>
                  )}
                  <SkillPicker
                    label="Skills you have"
                    vocab={vocab.filter((s) => !absent.includes(s))}
                    items={known}
                    change={(items) => {
                      setKnown(items)
                      setNone(false)
                    }}
                  />
                  {!known.length && (
                    <label>
                      <input type="checkbox" checked={none} onChange={(e) => setNone(e.target.checked)} />{' '}
                      Confirm an empty skill list (otherwise unknown)
                    </label>
                  )}
                  <SkillPicker
                    label="Skills you confirm are missing"
                    vocab={vocab.filter((s) => !known.includes(s))}
                    items={absent}
                    change={setAbsent}
                  />
                  <div className="pair">
                    <label>
                      Qualifications (comma-separated)
                      <input
                        disabled={noEdu}
                        value={edu}
                        placeholder="B.Tech, B.Sc"
                        onChange={(e) => setEdu(e.target.value)}
                      />
                    </label>
                    <label>
                      Experience in months
                      <input
                        type="number"
                        min="0"
                        value={exp}
                        placeholder="Unknown"
                        onChange={(e) => setExp(e.target.value)}
                      />
                    </label>
                  </div>
                  <label>
                    <input type="checkbox" checked={noEdu} onChange={(e) => setNoEdu(e.target.checked)} />{' '}
                    Confirm no qualifications
                  </label>
                  <label>
                    Reviewed project or work summary
                    <textarea
                      rows={4}
                      maxLength={50000}
                      value={work}
                      placeholder="Describe your work without personal or contact details."
                      onChange={(e) => setWork(e.target.value)}
                    />
                  </label>
                  <p>Leave unavailable details blank. Only confirmed skills count toward coverage.</p>
                  <button className="primary" disabled={vocabFailed} onClick={() => analyze([], true)}>
                    Confirm & compare <ArrowRight />
                  </button>
                </section>
                <aside className="panel">
                  <h2>
                    <FileText /> Compare a vacancy
                  </h2>
                  <p>
                    Optional. Use only explicit requirements. Check alternatives and degree equivalence
                    yourself. The app checks the quote against the original wording but cannot interpret
                    it.
                  </p>
                  <label>
                    <input
                      type="checkbox"
                      checked={jobOpen}
                      onChange={(e) => setJobOpen(e.target.checked)}
                    />{' '}
                    Include a job description
                  </label>
                  {jobOpen && (
                    <>
                      <textarea
                        aria-label="Job description"
                        rows={6}
                        placeholder="Paste the vacancy here…"
                        maxLength={50000}
                        value={jd}
                        onChange={(e) => {
                          setJd(e.target.value)
                          setJob(undefined)
                        }}
                      />
                      <button className="outline" disabled={!jd.trim()} onClick={detectJob}>
                        Detect job skills
                      </button>
                      {job && (
                        <>
                          <Evidence draft={job} />
                          <p>Suggested labels only. Review the wording before confirming any rule.</p>
                          {Object.entries(job.requirement_hints).map(
                            ([label, names]) =>
                              names.length > 0 && (
                                <p key={label}>
                                  <b>{label}</b> · {names.join(', ')}
                                </p>
                              ),
                          )}
                          {job.certifications.length > 0 && (
                            <p>Check credentials manually · {job.certifications.join(', ')}</p>
                          )}
                          {job.warnings.slice(1).map((w) => (
                            <p key={w}>{w}</p>
                          ))}
                          <SkillPicker
                            label="Target skills"
                            vocab={vocab}
                            items={targets}
                            change={(items) => {
                              setTargets(items)
                              setMust(must.filter((s) => items.includes(s)))
                            }}
                          />
                          {targets.length ? (
                            <b>Mark mandatory skills</b>
                          ) : (
                            <p>
                              No target skills selected. Add supported skills above or compare text only.
                            </p>
                          )}
                          <Tags items={targets} selected={must} change={setMust} />
                          <label>
                            Minimum months
                            <input
                              type="number"
                              min="0"
                              value={min}
                              onChange={(e) => setMin(e.target.value)}
                            />
                          </label>
                          <label>
                            Accepted qualifications (any one, comma-separated)
                            <input
                              placeholder="B.Tech, B.Sc"
                              value={degrees}
                              onChange={(e) => setDegrees(e.target.value)}
                            />
                          </label>
                          {(must.length > 0 || min !== '' || degrees.trim()) && (
                            <label>
                              Copy the exact mandatory clause from the job
                              <textarea
                                maxLength={50000}
                                value={quote}
                                onChange={(e) => setQuote(e.target.value)}
                              />
                            </label>
                          )}
                        </>
                      )}
                    </>
                  )}
                  <details>
                    <summary>Original resume text</summary>
                    <pre>{draft.text}</pre>
                  </details>
                </aside>
              </div>
            )}
            {step >= 2 && current && (
              <div className="layout results">
                <aside className="panel">
                  <h2>Baseline fit</h2>
                  <p>21 career paths · Partial scores are unranked.</p>
                  <input
                    type="search"
                    aria-label="Filter paths"
                    placeholder="Filter paths…"
                    value={filter}
                    onChange={(e) => setFilter(e.target.value)}
                  />
                  {!results.some(({ baseline: r }) =>
                    r.role_title.toLowerCase().includes(filter.trim().toLowerCase()),
                  ) && <p role="status">No matching path. Try another term.</p>}
                  <div className="rankings">
                    {[...results]
                      .sort(
                        (a, b) =>
                          Number(b.baseline.role_code === 'job') - Number(a.baseline.role_code === 'job'),
                      )
                      .filter(({ baseline: r }) =>
                        r.role_title.toLowerCase().includes(filter.trim().toLowerCase()),
                      )
                      .map(({ baseline: r }) => (
                        <button
                          aria-pressed={r === baseline}
                          className={'role ' + (r === baseline ? 'chosen' : '')}
                          key={r.role_code}
                          onClick={() => setSelected(r.role_code)}
                        >
                          <b>{r.role_title}</b>
                          <span>
                            <ScoreLabel s={r} />
                          </span>
                          {r.compatibility != null && (
                            <progress aria-label={r.role_title} max={100} value={r.compatibility} />
                          )}
                        </button>
                      ))}
                  </div>
                  <p>
                    Scores measure alignment. Eligibility depends on confirmed rules. Neither predicts a
                    hiring decision.
                  </p>
                  <button className="link" onClick={() => go(1)}>
                    Edit profile or vacancy
                  </button>
                </aside>
                {step === 4 ? (
                  <Planner key={baseline.role_code} result={current} />
                ) : (
                  <section className="panel">
                    <h2>{baseline.role_title}</h2>
                    {baseline.source && (
                      <p>
                        O*NET® reference · {baseline.source}. These are suggested practice targets, not
                        employer rules.
                      </p>
                    )}
                    {step === 2 ? (
                      <>
                        <div className="stats">
                          <div>
                            Skill coverage<b>{percent(baseline.skill_coverage)}</b>
                            {points(baseline.skill_points)} / 70 pts
                          </div>
                          <div>
                            Text overlap<b>{percent(baseline.text_similarity)}</b>
                            {points(baseline.text_points)} / 30 pts
                          </div>
                        </div>
                        <Compare rows={results} current={current} />
                        <p>Shared words · {baseline.overlapping_terms.join(', ') || 'None'}</p>
                        {baseline.mode !== 'hybrid' && (
                          <p className="notice">
                            Partial evidence. Review skills and provide relevant project text to enable
                            full scoring.
                          </p>
                        )}
                        <h3>Eligibility · {status(current.eligibility.status)}</h3>
                        {baseline.role_code === 'job' && (
                          <p>
                            Based only on the rules you confirmed. Verify other criteria with the
                            employer.
                          </p>
                        )}
                        {current.eligibility.checks.map((c) => (
                          <p key={c.rule}>
                            <b>
                              {c.rule.startsWith('skill:')
                                ? (current.mandatory.find((s) => s.toLowerCase() === c.rule.slice(6)) ??
                                  c.rule.slice(6))
                                : c.rule}{' '}
                              · {c.outcome}
                            </b>{' '}
                            — {c.reason}
                          </p>
                        ))}
                        {baseline.role_code === 'job' && quote && <blockquote>{quote}</blockquote>}
                        <button className="primary" onClick={() => go(3)}>
                          Simulate a change <ArrowRight />
                        </button>
                      </>
                    ) : (
                      <>
                        <p>
                          Try skills across all roles. Your reviewed profile, work summary and actual
                          eligibility stay unchanged.
                        </p>
                        <div className="stats">
                          <div>
                            Before
                            <b>
                              <ScoreLabel s={baseline} />
                            </b>
                          </div>
                          <div>
                            Hypothetical
                            <b>
                              <ScoreLabel s={scenario} />
                            </b>
                            {current.delta !== null
                              ? '+' + points(current.delta) + ' points'
                              : 'Coverage ' + percent(scenario.skill_coverage)}
                          </div>
                        </div>
                        {baseline.skill_coverage === null ? (
                          <p className="notice">
                            Review your profile and confirm your skills or an empty list before
                            simulating.
                          </p>
                        ) : !added.length &&
                          !baseline.explanations.some((g) => g.status !== 'matched') ? (
                          <p>No additional target skills to simulate for this role.</p>
                        ) : (
                          <Tags
                            items={[
                              ...new Set([
                                ...added,
                                ...baseline.explanations
                                  .filter((g) => g.status !== 'matched')
                                  .flatMap((g) => g.options),
                              ]),
                            ]}
                            selected={added}
                            change={(s) => analyze(s)}
                          />
                        )}
                        <div className="actions">
                          <button className="link" disabled={!added.length} onClick={() => analyze([])}>
                            <RotateCcw /> Reset
                          </button>
                          <button className="primary" onClick={() => go(4)}>
                            Plan from baseline <ArrowRight />
                          </button>
                        </div>
                      </>
                    )}
                    <Report
                      key={baseline.role_code + step + added.join()}
                      row={step === 2 ? { ...current, scenario: baseline, delta: 0 } : current}
                    />
                    <h3>{step === 2 ? 'Skill evidence' : 'Simulated evidence'}</h3>
                    {(step === 2 ? baseline : scenario).explanations.map((g) => (
                      <div className="group" key={g.options[0]}>
                        <div>
                          <b>{g.options.join(' or ')}</b>
                          {g.matched_skills.length > 0 && g.options.length > 1 && (
                            <p>Matched through {g.matched_skills.join(', ')}</p>
                          )}
                          <p>{g.rationale}</p>
                        </div>
                        <div>
                          <span className={'pill ' + g.status}>{g.status}</span> {g.earned_weight}/
                          {g.weight}
                        </div>
                      </div>
                    ))}
                  </section>
                )}
              </div>
            )}
          </fieldset>
        </div>
        <footer>
          <a href="/notices.txt">Third-party notices</a> · CareerBridge AI · Role data adapted from the{' '}
          <a target="_blank" rel="noopener noreferrer" href="https://www.onetcenter.org/database.html">
            O*NET® 31.0 Database
          </a>{' '}
          by USDOL/ETA ·{' '}
          <a
            target="_blank"
            rel="noopener noreferrer"
            href="https://creativecommons.org/licenses/by/4.0/"
          >
            CC BY 4.0
          </a>
          . Occupations filtered and skills normalized. O*NET® is a USDOL/ETA trademark. USDOL/ETA has not
          approved, endorsed or tested these modifications.
        </footer>
      </main>
    </>
  )
}
createRoot(document.getElementById('root')!).render(<App />)
