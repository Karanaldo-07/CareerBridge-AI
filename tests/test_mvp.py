import asyncio

import httpx
import pytest

from backend.analysis import Analysis, analyze
from backend.api import app
from backend.evaluate import Case, evaluate

TEXT = "Develop interactive web interfaces and websites."
JOB = {"text": TEXT + " SQL required.", "skills": ["SQL", "JS"],
       "mandatory": ["SQL"], "excerpt": "SQL required."}


def request(path, method="POST", **kwargs):
    async def send():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                     base_url="http://localhost") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(send())


def test_parse_and_vocabulary():
    r = request("/parse", content="Skills: JS", headers={"Content-Type": "text/plain"})
    assert r.json()["technical_skills"] == ["JavaScript"]
    assert "JavaScript" in request("/skills", "GET").json()
    assert r.headers["cache-control"] == "no-store"


def test_parse_errors():
    assert request("/parse", content="hi").status_code == 415
    assert request("/parse", content=b"invalid", headers={"Content-Type": "application/pdf"}).status_code == 422
    assert request("/parse", content="hi", headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403


def test_simulation_and_reset():
    args = Analysis(candidate={"technical_skills": ["JS"], "confirmed_missing_skills": ["SQL"]},
                    job=JOB, experience_text=TEXT, additions=["SQL", "SQL"])
    before = args.model_dump()
    rows = analyze(args)
    assert len(rows) == 4 and before == args.model_dump()
    assert all(r["scenario"]["text_similarity"] == r["baseline"]["text_similarity"] for r in rows)
    assert rows[-1]["delta"] == pytest.approx(35)
    assert rows[-1]["eligibility"].status == "ineligible"
    assert rows[0]["eligibility"].status == "no_confirmed_requirements"
    reset = analyze(args.model_copy(update={"additions": []}))
    assert all(r["baseline"] == r["scenario"] == old["baseline"] for r, old in zip(reset, rows))


@pytest.mark.parametrize("candidate,status", [
    ({}, "insufficient_information"), ({"technical_skills": ["SQL"]}, "eligible"),
    ({"experience_months": 0, "technical_skills": []}, "insufficient_information")])
def test_job_rules(candidate, status):
    result = request("/analyze", json={"candidate": candidate, "job": JOB}).json()[-1]
    assert result["eligibility"]["status"] == status
    assert result["baseline"]["compatibility"] is None


@pytest.mark.parametrize("payload", [
    {"job": dict(JOB, excerpt="fiction")},
    {"job": dict(JOB, mandatory=["Docker"])},
    {"additions": ["Git"]},
    {"candidate": {"technical_skills": ["JavaScript"], "confirmed_missing_skills": ["JS"]}},
    {"candidate": {"technical_skills": ["invalid"]}},
])
def test_review_required(payload):
    assert request("/analyze", json={"candidate": {}, **payload}).status_code == 422


def test_roadmap_contract():
    task = {"skill": "SQL", "gain": 35, "mandatory": True, "hours": 3, "deliverable": "Join two tables"}
    data = {"tasks": [task], "weekly_hours": 2}
    result = request("/plan", json=data).json()
    assert result["pending"] is None
    assert result["ordered"] == ["SQL"]
    assert result["blocks"] == [
        {"week": 1, "skill": "SQL", "hours": 2, "deliverable": task["deliverable"]},
        {"week": 2, "skill": "SQL", "hours": 1, "deliverable": task["deliverable"]},
    ]
    assert request("/plan", json=dict(data, weekly_hours=0)).status_code == 422
    assert request("/plan", json=dict(data, tasks=[task, task])).status_code == 422


def test_evaluation_synthetic_only():
    assert evaluate([])["precision"] is None
    row = Case(text="Skills: JS, Git", expected_skills=["JavaScript", "CSS"],
               candidate={"technical_skills": ["JS", "Git"]}, experience_text=TEXT,
               acceptable_roles=["15-1254.00"])
    data = evaluate([row, row.model_copy(update={"experience_text": ""})])
    assert data["samples"] == 2 and data["f1"] == .5
    assert all(v["count"] == 1 for v in data["top1"].values())
    assert TEXT not in str(data)

