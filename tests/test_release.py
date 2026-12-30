from collections import deque

import pytest
from fastapi.testclient import TestClient

from backend import api
from backend.analysis import Analysis, Job, analyze
from backend.paths import library
from backend.resume import parse_text
from backend.schemas import CandidateProfile
from backend.showcase import examples
from backend.skills import ALIASES, normalize_skill
from backend.trial import cases, evaluate

client = TestClient(api.app, base_url="http://127.0.0.1")


@pytest.mark.parametrize(
    "alias,expected",
    [
        ("K8s", "Kubernetes"),
        ("pySpark", "Spark"),
        ("SQL Server", "SQL Server"),
        ("React Native", "React Native"),
        ("RESTful APIs", "REST API"),
        ("AWS IAM", "IAM"),
        ("CI-CD", "CI/CD"),
        ("Postgres", "PostgreSQL"),
        ("Power-BI", "Power BI"),
    ],
)
def test_new_aliases(alias, expected):
    assert normalize_skill(alias) == expected
    assert parse_text("Skills: " + alias).technical_skills == [expected]


@pytest.mark.parametrize(
    "text,months",
    [
        ("Fresher", 0),
        ("3 years of professional experience", 36),
        ("6 months work experience", 6),
        ("Senior developer", None),
        ("1-2 years of experience", None),
        ("Fresher\nExperience: 12 months", None),
    ],
)
def test_experience_requires_evidence(text, months):
    assert parse_text(text).experience_months == months


def test_credentials_are_hints_not_skills_or_proof():
    draft = parse_text("B.Com\nPreparing for AZ-900 and CCNA\nPursuing MBA")
    assert draft.education == ["B.Com"]
    assert set(draft.certifications) == {"Azure Fundamentals", "CCNA"}
    assert draft.technical_skills is None


def test_uncertain_context():
    d = parse_text(
        "My team uses SQL but I use Python. Docker training starts soon. No React. I go to work."
    )
    assert set(d.review_skills) == {"SQL", "Docker", "React"}
    assert set(d.technical_skills) - set(d.review_skills) == {"Python"}


def test_job_hints_do_not_create_rules():
    text = "SQL required. Python preferred. Java or Go needed. Docker not required."
    d = parse_text(text)
    assert d.requirement_hints["required"] == ["SQL"]
    assert d.requirement_hints["preferred"] == ["Python"]
    assert d.requirement_hints["excluded"] == ["Docker"]
    assert "Java" in d.requirement_hints["review"]
    job = Job(text=text, skills=["SQL"])
    assert not job.mandatory


def test_reviewed_degree_variants():
    job = Job(
        text="B.Tech required",
        qualifications=["B.Tech"],
        excerpt="B.Tech required",
        skills=[],
    )
    req = Analysis(
        candidate=CandidateProfile(education=["Bachelor of Technology"]), job=job
    )
    assert analyze(req)[-1]["eligibility"].status == "eligible"


def test_catalog_coverage_and_boundaries():
    assert len(ALIASES) >= 145
    assert len(library()) == 21
    result = client.post(
        "/analyze",
        json={
            "candidate": {"technical_skills": ["Python", "SQL"]},
            "experience_text": "Develop software applications",
            "expanded": True,
        },
    )
    assert result.status_code == 200
    rows = result.json()
    assert len(rows) == 21
    for r in rows:
        assert r["baseline"]["source"]
        assert r["baseline"]["compatibility"] == pytest.approx(
            r["baseline"]["skill_points"] + r["baseline"]["text_points"]
        )
        assert r["eligibility"]["status"] == "no_confirmed_requirements"


def test_public_examples_are_finite_and_reproducible():
    public = list(examples())
    assert len(public) == 3
    assert list(examples()) == public
    for case in public:
        vacancy = case["rows"][0]
        assert len(case["rows"]) == 22
        assert vacancy["delta"] == pytest.approx(35)
        assert vacancy["eligibility"].status == "ineligible"
        assert [b["hours"] for b in case["plans"][2]["blocks"]] == [3, 2]


def test_synthetic_quality_gate():
    assert not {r[2] for r in cases("dev")} & {r[2] for r in cases("eval")}
    stats = evaluate("eval")
    assert stats["count"] == 32
    assert stats["f1"] >= 0.95
    assert stats["top1"]["current"]["correct"] >= 26
    assert evaluate("challenge")["f1"] >= 0.90


def test_rate_limit_recovers(monkeypatch):
    monkeypatch.setattr(api, "_recent", deque(maxlen=2))
    monkeypatch.setattr(api, "monotonic", lambda: 1)
    for _ in range(2):
        assert client.post("/analyze", json={"candidate": {}}).status_code == 200
    response = client.post("/analyze", json={"candidate": {}})
    assert response.status_code == 429
    assert response.headers["cache-control"] == "no-store"
    monkeypatch.setattr(api, "monotonic", lambda: 61)
    assert client.post("/analyze", json={"candidate": {}}).status_code == 200


def test_no_schema_and_bounded_plan():
    assert client.get("/openapi.json").status_code == 404
    tasks = [
        {
            "skill": s,
            "mandatory": False,
            "gain": 1,
            "hours": 900,
            "deliverable": "practice",
        }
        for s in ["SQL", "Excel"]
    ]
    response = client.post("/plan", json={"tasks": tasks, "weekly_hours": 1})
    assert response.status_code == 422
    assert "camera=()" in response.headers["permissions-policy"]


@pytest.mark.parametrize(
    "clause", ["SQL optional.", "SQL not required.", "SQL preferred.", "SQL is a plus."]
)
def test_explicit_preference_cannot_become_a_gate(clause):
    response = client.post(
        "/analyze",
        json={
            "candidate": {},
            "job": {
                "skills": ["SQL"],
                "mandatory": ["SQL"],
                "text": clause,
                "excerpt": clause,
            },
        },
    )
    assert response.status_code == 422
    assert "cannot be mandatory" in response.text
