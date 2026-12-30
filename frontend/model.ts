export type Draft = {
  certifications: string[]
  requirement_hints: Record<string, string[]>
  text: string
  review_skills: string[]
  technical_skills: string[] | null
  education: string[] | null
  experience_months: number | null
  warnings: string[]
  evidence: Record<string, string[]>
  mentions: { canonical: string; start: number; end: number; text: string }[]
}
export type Group = {
  options: string[]
  status: string
  matched_skills: string[]
  earned_weight: number
  weight: number
  rationale: string
}
export type Score = {
  source?: string
  role_code: string
  role_title: string
  mode: string
  skill_coverage: number | null
  text_similarity: number | null
  skill_points: number | null
  text_points: number | null
  compatibility: number | null
  overlapping_terms: string[]
  total_weight: number
  matched_weight: number | null
  explanations: Group[]
}
export type Result = {
  baseline: Score
  scenario: Score
  delta: number | null
  mandatory: string[]
  eligibility: { status: string; checks: { rule: string; outcome: string; reason: string }[] }
}
export type Plan = {
  pending: string | null
  ordered: string[]
  blocks: { week: number; skill: string; hours: number; deliverable: string }[]
}
export type Metrics = {
  source?: string
  mean_ms?: number
  samples: number
  median_ms: number
  cpu: string
  version: string
  precision: number | null
  recall: number | null
  f1: number | null
  top1: Record<string, { hits: number; count: number }>
}
export async function api<T>(url: string, body?: unknown): Promise<T> {
  const pdf = body instanceof File
  const text = typeof body === 'string'
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), 20000)
  try {
    const response = await fetch(url, {
      signal: controller.signal,
      cache: 'no-store',
      ...(body === undefined
        ? {}
        : {
            method: 'POST',
            headers: {
              'Content-Type': pdf ? 'application/pdf' : text ? 'text/plain' : 'application/json',
            },
            body: pdf || text ? body : JSON.stringify(body),
          }),
    })
    const data = await response.json()
    if (!response.ok)
      throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed. Please retry.')
    return data
  } catch (e) {
    if (controller.signal.aborted)
      throw new Error('The local service took too long. Retry or paste a shorter example.')
    if (e instanceof TypeError || e instanceof SyntaxError)
      throw new Error('Cannot reach the local service. Check the server and retry.')
    throw e
  } finally {
    clearTimeout(timer)
  }
}
export const percent = (x: number | null) => (x == null ? '—' : (100 * x).toFixed(1) + '%')
export const points = (x: number | null) => (x == null ? '—' : x.toFixed(1))
export const demo = `Skills: HTML, CSS, JavaScript, Git
Education: B.Tech
Graduation year: 2026
Experience: 0 months
Project: Develop interactive web interfaces and websites. Optimize website performance for browsers and devices.`
export const list = (s: string) =>
  s
    .split(',')
    .map((v) => v.trim())
    .filter(Boolean)
export const toggle = (items: string[], s: string) =>
  items.includes(s) ? items.filter((v) => v !== s) : [...items, s]
export const months = (s: string) => (s.trim() === '' ? null : Number(s))
