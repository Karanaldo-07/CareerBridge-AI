from dataclasses import asdict
from functools import lru_cache

from pydantic import Field, model_validator

from . import planning
from .catalog import Decision, load_profiles
from .eligibility import check_eligibility
from .hybrid import default_engine
from .paths import expanded_engine, library
from .recommendation import explain_skill_group
from .resume import hints, qualification
from .schemas import CandidateProfile, CareerProfile, Schema, Text
from .skills import find_skills, normalize_skill


def canonical(labels):
    result = []
    for label in labels:
        skill = normalize_skill(label)
        if not skill:
            raise ValueError("Choose a skill from the supported vocabulary")
        if skill not in result:
            result.append(skill)
    return result


class Job(Schema):
    text: Text = Field(max_length=50000)
    skills: list[Text]
    mandatory: list[Text] = Field(default_factory=list)
    minimum_months: int | None = Field(default=None, ge=0)
    qualifications: list[Text] = Field(default_factory=list)
    excerpt: str = ""

    @model_validator(mode="after")
    def confirm_rules(self):
        self.skills = canonical(self.skills)
        self.mandatory = canonical(self.mandatory)
        if not set(self.mandatory).issubset(self.skills):
            raise ValueError("Review mandatory skills against the target list")
        if self.mandatory or self.minimum_months is not None or self.qualifications:
            if not self.excerpt.strip() or self.excerpt.strip() not in self.text:
                raise ValueError("Copy the mandatory clause from this job description")
            # An excerpt proves provenance only. Its meaning still needs a human.
            tagged = "Skills: " + self.excerpt
            mentions = find_skills(tagged)
            evidence = {m.canonical for m in mentions}
            if not set(self.mandatory) <= evidence:
                raise ValueError("Include every mandatory skill in the copied clause")
            signals = hints(tagged, mentions)
            contradicted = set(signals["preferred"] + signals["excluded"]) - set(
                signals["required"]
            )
            if contradicted.intersection(self.mandatory):
                raise ValueError(
                    "Check the clause. Optional or excluded skills cannot be mandatory."
                )
        return self


class Analysis(Schema):
    expanded: bool = False
    candidate: CandidateProfile
    experience_text: str = Field(default="", max_length=50000)
    job: Job | None = None
    additions: list[Text] = Field(default_factory=list)


@lru_cache(maxsize=1)
def profiles():
    return load_profiles()


def job_result(candidate, job, similarity, terms):
    known, absent = (
        set(candidate.technical_skills or []),
        set(candidate.confirmed_missing_skills or []),
    )
    explanations = [
        explain_skill_group(
            known,
            absent,
            Decision(
                skill=name,
                weight=1,
                rationale="Reviewed vacancy skill. All job skills share equal weight.",
            ),
        )
        for name in job.skills
    ]
    matched = (
        None
        if candidate.technical_skills is None
        else sum(e["earned_weight"] for e in explanations)
    )
    coverage = (
        matched / len(explanations) if matched is not None and explanations else None
    )
    full = coverage is not None and similarity is not None
    mode = (
        "hybrid"
        if full
        else "skills_only"
        if coverage is not None
        else "text_only"
        if similarity is not None
        else "unavailable"
    )
    return {
        "role_code": "job",
        "role_title": "Your vacancy",
        "mode": mode,
        "total_weight": len(job.skills),
        "matched_weight": matched,
        "explanations": explanations,
        "skill_coverage": coverage,
        "text_similarity": similarity,
        "overlapping_terms": terms,
        "skill_points": 70 * coverage if full else None,
        "text_points": 30 * similarity if full else None,
        "compatibility": 70 * coverage + 30 * similarity if full else None,
    }


def analyze(request: Analysis):
    candidate = request.candidate.model_copy(deep=True)
    if candidate.technical_skills is not None:
        candidate.technical_skills = canonical(candidate.technical_skills)
    candidate.confirmed_missing_skills = canonical(
        candidate.confirmed_missing_skills or []
    )
    additions = canonical(request.additions)
    if additions and candidate.technical_skills is None:
        raise ValueError("Review your skill list before simulating a change")
    if candidate.education:
        candidate.education = [qualification(v) for v in candidate.education]
    catalog = library() if request.expanded else profiles()
    engine = expanded_engine() if request.expanded else default_engine()
    summary = request.experience_text
    baseline = engine.rank(candidate, experience_text=summary)
    simulated = candidate.model_copy(deep=True)
    if additions:
        simulated.technical_skills = sorted(
            set(candidate.technical_skills).union(additions)
        )
        simulated.confirmed_missing_skills = sorted(
            set(candidate.confirmed_missing_skills) - set(additions)
        )
    scenario = (
        engine.rank(simulated, experience_text=summary) if additions else baseline
    )
    roles = {code: role.as_career() for code, role in catalog.items()}
    rows = baseline["ranked"] + baseline["unranked"]
    after = {r["role_code"]: r for r in scenario["ranked"] + scenario["unranked"]}
    job = request.job
    if job:
        overlap = engine.job_overlap(candidate, summary, job.text)
        rows.append(job_result(candidate, job, *overlap))
        after["job"] = job_result(simulated, job, *overlap)
        roles["job"] = CareerProfile(
            title="Your vacancy",
            mandatory_skills=job.mandatory,
            minimum_experience_months=job.minimum_months,
            accepted_qualifications=[qualification(v) for v in job.qualifications],
            requirement_sources={"reviewed": job.excerpt} if job.excerpt else {},
        )
    results = []
    for row in rows:
        code = row["role_code"]
        next_row = after[code]
        delta = (
            None
            if row["compatibility"] is None
            else next_row["compatibility"] - row["compatibility"]
        )
        if request.expanded and code != "job":
            occ = catalog[code].occupation
            row["source"] = (
                f"{getattr(occ, 'source_title', occ.title)} · {getattr(occ, 'source_code', occ.code)}"
            )
        results.append(
            {
                "baseline": row,
                "scenario": next_row,
                "delta": delta,
                "eligibility": check_eligibility(candidate, roles[code]),
                "mandatory": roles[code].mandatory_skills,
            }
        )
    return results


class StudyTask(Schema):
    skill: Text = Field(max_length=80)
    mandatory: bool
    gain: float = Field(ge=0, le=100, allow_inf_nan=False)
    hours: int = Field(ge=1, le=1000)
    deliverable: Text = Field(max_length=400)


class Plan(Schema):
    tasks: list[StudyTask] = Field(min_length=1, max_length=50)
    weekly_hours: int = Field(ge=1, le=168)


def make_plan(request: Plan):
    if sum(t.hours for t in request.tasks) > 1040:
        raise ValueError("Plan up to 1,040 hours at a time.")
    gaps = [planning.Gap(t.skill, t.mandatory, t.gain, t.hours) for t in request.tasks]
    goals = {t.skill: t.deliverable for t in request.tasks}
    if len(
        {(normalize_skill(t.skill) or t.skill).casefold() for t in request.tasks}
    ) != len(gaps):
        raise ValueError("Choose one study task per skill")
    ordered = planning.order_gaps(gaps)
    blocks = planning.schedule_weeks(ordered, request.weekly_hours)
    return {
        "pending": None,
        "ordered": [g.skill for g in ordered],
        "blocks": [dict(asdict(b), deliverable=goals[b.skill]) for b in blocks],
    }
