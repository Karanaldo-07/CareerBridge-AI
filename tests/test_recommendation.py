import pytest

from backend.catalog import RoleProfile, load_profiles
from backend.recommendation import (
    build_role_recommendation,
    explain_role_skills,
    explain_skill_group,
    match_skill_group,
    matched_group_skills,
    matched_role_weight,
    normalize_candidate_skills,
    normalize_missing_skills,
    skill_group_status,
    total_role_weight,
    weighted_skill_coverage,
)
from backend.schemas import CandidateProfile


@pytest.fixture(scope="module")
def roles():
    return load_profiles()


@pytest.mark.parametrize("code, expected", [
    ("15-1252.00", 9),
    ("15-2051.00", 13),
    ("15-1254.00", 12),
])
def test_total_role_weight(roles, code, expected):
    assert total_role_weight(roles[code]) == expected


def test_alternatives_share_one_weight(roles):
    web = roles["15-1254.00"]
    ui = next(item for item in web.selections if item.skill == "React")
    role = RoleProfile(occupation=web.occupation, selections=[ui])
    assert total_role_weight(role) == 1


def test_empty_selections_have_zero_weight(roles):
    role = RoleProfile(occupation=roles["15-1252.00"].occupation, selections=[])
    assert total_role_weight(role) == 0


@pytest.mark.parametrize("skills, expected", [
    (["Python", "python"], {"Python"}),
    (["JS", "ReactJS"], {"JavaScript", "React"}),
    (["C++", "C#"], {"C++", "C#"}),
    (["Python", "UnknownTool"], {"Python"}),
    ([], set()),
    (None, None),
    (["UnknownTool"], set()),
])
def test_normalize_candidate_skills(skills, expected):
    candidate = CandidateProfile(
        technical_skills=skills,
        confirmed_missing_skills=["Git"],
        projects=[{"title": "Demo", "skills": ["SQL"]}],
    )
    before = candidate.model_dump()
    assert normalize_candidate_skills(candidate) == expected
    assert candidate.model_dump() == before


@pytest.mark.parametrize("code, primary, skills, expected", [
    ("15-1252.00", "Python", {"Python"}, True),
    ("15-1252.00", "Python", {"Java"}, True),
    ("15-1252.00", "Python", {"Python", "Java"}, True),
    ("15-1252.00", "Python", {"SQL"}, False),
    ("15-1254.00", "React", {"Angular"}, True),
    ("15-1252.00", "PostgreSQL", {"MySQL"}, True),
    ("15-1252.00", "Python", set(), False),
    ("15-1252.00", "SQL", {"SQL", "Git"}, True),
])
def test_match_skill_group(roles, code, primary, skills, expected):
    selection = next(item for item in roles[code].selections if item.skill == primary)
    before = skills.copy()
    assert match_skill_group(skills, selection) is expected
    assert skills == before


@pytest.mark.parametrize("skills, expected", [
    (set(), 0),
    ({"Python"}, 2),
    ({"Java"}, 2),
    ({"Python", "Java"}, 2),
    ({"Python", "SQL", "Git"}, 6),
    ({"Python", "Java", "SQL", "Git", "Docker"}, 7),
    ({"Python", "Java", "SQL", "Git", "Linux", "Docker", "PostgreSQL", "MySQL"}, 9),
    ({"GitHub", "Excel"}, 0),
])
def test_matched_role_weight(roles, skills, expected):
    before = skills.copy()
    result = matched_role_weight(skills, roles["15-1252.00"])
    assert type(result) is int
    assert result == expected
    assert skills == before


@pytest.mark.parametrize("code, skills, expected", [
    ("15-1252.00", ["Python"], 2 / 9),
    ("15-1252.00", ["Python", "Java"], 2 / 9),
    ("15-1252.00", ["Python", "SQL", "Git"], 6 / 9),
    ("15-1252.00", ["Python", "SQL", "Git", "Docker"], 7 / 9),
    ("15-1252.00", ["Java", "SQL", "Git", "Docker", "Linux", "Postgres"], 1.0),
    ("15-1252.00", [], 0.0),
    ("15-1252.00", ["Excel"], 0.0),
    ("15-1252.00", None, None),
    ("15-2051.00", ["sklearn", "Excel", "Power BI"], 3 / 13),
    ("15-1254.00", ["JS", "ReactJS", "Angular", "Vue.js"], 3 / 12),
])
def test_weighted_skill_coverage(roles, code, skills, expected):
    candidate = CandidateProfile(technical_skills=skills)
    coverage = weighted_skill_coverage(candidate, roles[code])
    if expected is None:
        assert coverage is None
    else:
        assert isinstance(coverage, float)
        assert coverage == expected


def test_weighted_skill_coverage_without_targets(roles):
    empty = RoleProfile(occupation=roles["15-1252.00"].occupation, selections=[])
    assert weighted_skill_coverage(CandidateProfile(technical_skills=["Git"]), empty) is None


@pytest.mark.parametrize("code, primary, skills, expected", [
    ("15-1252.00", "Python", {"Python"}, ["Python"]),
    ("15-1252.00", "Python", {"Java"}, ["Java"]),
    ("15-1252.00", "Python", {"Python", "Java"}, ["Java", "Python"]),
    ("15-1252.00", "Python", {"SQL"}, []),
    ("15-1254.00", "React", {"React", "Angular"}, ["Angular", "React"]),
    ("15-1252.00", "SQL", set(), []),
])
def test_matched_group_skills(roles, code, primary, skills, expected):
    selection = next(item for item in roles[code].selections if item.skill == primary)
    before = skills.copy()
    evidence = matched_group_skills(skills, selection)
    assert evidence == expected
    assert skills == before
    assert bool(evidence) == match_skill_group(skills, selection)


@pytest.mark.parametrize("code, primary, known, missing, expected", [
    ("15-1252.00", "Python", {"Python"}, set(), "matched"),
    ("15-1252.00", "Python", {"Java"}, {"Python"}, "matched"),
    ("15-1252.00", "Python", set(), {"Python", "Java"}, "missing"),
    ("15-1252.00", "Python", set(), {"Python"}, "unconfirmed"),
    ("15-1252.00", "Python", set(), set(), "unconfirmed"),
    ("15-1252.00", "SQL", {"Git"}, {"SQL", "Docker"}, "missing"),
    ("15-1254.00", "React", {"SQL"}, {"React", "Angular"}, "unconfirmed"),
    ("15-1254.00", "React", {"Vue.js"}, {"React", "Angular"}, "matched"),
])
def test_skill_group_status(roles, code, primary, known, missing, expected):
    selection = next(item for item in roles[code].selections if item.skill == primary)
    before = known.copy(), missing.copy()
    assert skill_group_status(known, missing, selection) == expected
    assert (known, missing) == before


@pytest.mark.parametrize("known, missing, status, matches, earned", [
    ({"Python"}, set(), "matched", ["Python"], 2),
    ({"Python", "Java"}, set(), "matched", ["Java", "Python"], 2),
    (set(), {"Python", "Java"}, "missing", [], 0),
    (set(), {"Python"}, "unconfirmed", [], 0),
    (set(), set(), "unconfirmed", [], 0),
])
def test_explain_skill_group(roles, known, missing, status, matches, earned):
    role = roles["15-1252.00"]
    selection = next(item for item in role.selections if item.skill == "Python")
    assert explain_skill_group(known, missing, selection) == {
        "options": ["Python", "Java"],
        "matched_skills": matches,
        "status": status,
        "weight": 2,
        "earned_weight": earned,
        "rationale": selection.rationale,
    }


@pytest.mark.parametrize("code", ["15-1252.00", "15-2051.00", "15-1254.00"])
def test_explain_skill_group_totals(roles, code):
    role = roles[code]
    known = {"Java", "Git", "React", "Angular", "Excel", "Power BI", "MySQL"}
    explanations = [explain_skill_group(known, set(), item) for item in role.selections]
    assert sum(row["earned_weight"] for row in explanations) == matched_role_weight(known, role)
    assert sum(row["weight"] for row in explanations) == total_role_weight(role)
    for row, item in zip(explanations, role.selections):
        assert row["rationale"] == item.rationale
        assert row["options"] == list(item.options)


@pytest.mark.parametrize("code, count", [
    ("15-1252.00", 6),
    ("15-2051.00", 8),
    ("15-1254.00", 8),
])
def test_explain_role_skills_in_catalog_order(roles, code, count):
    role = roles[code]
    known = {"Python", "Java", "Git", "Angular", "React", "Power BI", "Excel"}
    missing = {"SQL", "Docker"}
    before = known.copy(), missing.copy(), role.model_dump()
    rows = explain_role_skills(known, missing, role)
    assert len(rows) == count
    assert rows == [explain_skill_group(known, missing, item) for item in role.selections]
    assert sum(row["earned_weight"] for row in rows) == matched_role_weight(known, role)
    assert (known, missing, role.model_dump()) == before


def test_explain_role_skills_mixed_evidence(roles):
    rows = explain_role_skills({"Python", "SQL", "Git"}, {"Docker"}, roles["15-1252.00"])
    assert [row["status"] for row in rows] == [
        "matched", "matched", "matched", "unconfirmed", "missing", "unconfirmed",
    ]
    assert [row["earned_weight"] for row in rows] == [2, 2, 2, 0, 0, 0]


def test_explain_role_skills_empty_role(roles):
    empty = RoleProfile(occupation=roles["15-1252.00"].occupation, selections=[])
    assert explain_role_skills({"Python"}, {"Docker"}, empty) == []


@pytest.mark.parametrize("missing, expected", [
    (["python", "Python"], {"Python"}),
    (["JS", "Postgres"], {"JavaScript", "PostgreSQL"}),
    (["C++", "C#"], {"C++", "C#"}),
    (["UnknownTool"], set()),
    ([], set()),
    (None, set()),
])
def test_normalize_missing_skills(missing, expected):
    candidate = CandidateProfile(technical_skills=["Git"], confirmed_missing_skills=missing)
    before = candidate.model_dump()
    result = normalize_missing_skills(candidate)
    assert isinstance(result, set)
    assert result == expected
    assert candidate.model_dump() == before


@pytest.mark.parametrize("skills, earned, coverage", [
    (["Python", "SQL", "Git"], 6, 6 / 9),
    (["Python", "Java"], 2, 2 / 9),
    (["Java", "SQL", "Git", "Linux", "Docker", "Postgres"], 9, 1.0),
    ([], 0, 0.0),
    (None, None, None),
])
def test_build_role_recommendation(roles, skills, earned, coverage):
    role = roles["15-1252.00"]
    candidate = CandidateProfile(technical_skills=skills)
    result = build_role_recommendation(candidate, role)
    assert result["matched_weight"] == earned
    assert result["total_weight"] == 9
    assert len(result["explanations"]) == 6
    assert set(result) == {
        "role_code", "role_title", "matched_weight", "total_weight",
        "skill_coverage", "explanations",
    }
    assert result["role_code"] == "15-1252.00"
    assert result["role_title"] == "Software Developers"
    assert result["skill_coverage"] == coverage


def test_build_role_recommendation_preserves_missing_evidence(roles):
    candidate = CandidateProfile(confirmed_missing_skills=["Postgres", "MySQL"])
    result = build_role_recommendation(candidate, roles["15-1252.00"])
    assert result["matched_weight"] is None
    assert [row["status"] for row in result["explanations"]] == ["unconfirmed"] * 5 + ["missing"]


def test_build_role_recommendation_empty_role(roles):
    empty = RoleProfile(occupation=roles["15-1252.00"].occupation, selections=[])
    result = build_role_recommendation(CandidateProfile(technical_skills=["Git"]), empty)
    assert result["explanations"] == []
    assert result["total_weight"] == 0
    assert result["skill_coverage"] is None


@pytest.mark.parametrize("skills, expected_codes", [
    (["Python", "SQL", "Git"], ["15-1252.00", "15-2051.00", "15-1254.00"]),
    (["JS", "HTML", "CSS"], ["15-1254.00", "15-1252.00", "15-2051.00"]),
    (["SQL", "Git", "pandas", "Excel"], ["15-2051.00", "15-1252.00", "15-1254.00"]),
    ([], ["15-1252.00", "15-1254.00", "15-2051.00"]),
    (None, []),
])
def test_rank_roles(roles, skills, expected_codes):
    from backend.recommendation import rank_roles

    candidate = CandidateProfile(technical_skills=skills)
    profiles = list(reversed(roles.values()))
    before = [role.occupation.code for role in profiles]
    results = rank_roles(candidate, profiles)
    assert [row["role_code"] for row in results] == expected_codes
    assert results == [build_role_recommendation(candidate, roles[code]) for code in expected_codes]
    assert [role.occupation.code for role in profiles] == before


def test_rank_roles_unavailable_and_zero(roles):
    from backend.recommendation import rank_roles

    candidate = CandidateProfile(technical_skills=[])
    empty = RoleProfile(occupation=roles["15-1252.00"].occupation, selections=[])
    web = roles["15-1254.00"]
    assert rank_roles(candidate, [empty, web]) == [build_role_recommendation(candidate, web)]
    assert rank_roles(candidate, []) == []
