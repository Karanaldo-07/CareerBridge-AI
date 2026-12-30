"""Export fixed examples only. Never load a local worksheet or user inputs."""

import json

from .analysis import Analysis, Job, Plan, StudyTask, analyze, make_plan
from .catalog import DATA
from .schemas import CandidateProfile

SAMPLES = [
    (
        "Web portfolio",
        "B.Tech · Fresher",
        "Develop interactive web interfaces and websites. Optimize website performance for browsers and devices.",
        ["HTML", "CSS", "JavaScript", "Git"],
        "SQL",
        "JavaScript",
        "Write and test a query joining orders and customers.",
    ),
    (
        "Sales reporting",
        "B.Com · 12 months",
        "Analyze sales data and produce financial reports. Create dashboards and explain trends.",
        ["Excel", "SQL", "Statistics", "Power BI"],
        "DAX",
        "SQL",
        "Create a measure for year-over-year sales and verify the totals.",
    ),
    (
        "Cloud operations",
        "BCA · 24 months",
        "Automate builds and container deployments. Maintain Linux systems and support cloud networks.",
        ["Linux", "AWS", "Docker", "Git", "Bash"],
        "Kubernetes",
        "Docker",
        "Deploy a test container locally and document a rollback.",
    ),
]


def examples():
    for label, education, summary, known, skill, preferred, goal in SAMPLES:
        quote = f"{skill} required."
        exercise = {
            "SQL": "Develop interactive web interfaces and websites.",
            "DAX": "Create dashboards for business reporting and analyze sales trends.",
            "Kubernetes": "Manage container deployments and automate Linux builds.",
        }[skill]
        job = Job(
            text=f"{exercise} {preferred} preferred. {quote}",
            skills=[preferred, skill],
            mandatory=[skill],
            excerpt=quote,
        )
        req = Analysis(
            candidate=CandidateProfile(
                technical_skills=known, confirmed_missing_skills=[skill]
            ),
            expanded=True,
            job=job,
            experience_text=summary,
            additions=[skill],
        )
        rows = analyze(req)
        task = StudyTask(
            skill=skill, mandatory=True, gain=35, hours=5, deliverable=goal
        )
        plans = [make_plan(Plan(tasks=[task], weekly_hours=h)) for h in range(1, 6)]
        yield {
            "label": label,
            "education": education,
            "summary": summary,
            "known": known,
            "skill": skill,
            "clause": job.text,
            "rows": [rows[-1], *rows[:-1]],
            "plans": plans,
        }


if __name__ == "__main__":
    (DATA.parent / "frontend/showcase/cases.json").write_text(
        json.dumps(
            list(examples()), ensure_ascii=False, default=lambda obj: obj.model_dump()
        ),
        encoding="utf8",
    )
