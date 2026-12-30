import pytest
from pydantic import ValidationError

from backend.catalog import (
    DATA,
    Catalog,
    Decision,
    RoleProfile,
    load_profiles,
    source_skill,
)
from backend.eligibility import check_eligibility
from backend.schemas import CandidateProfile


def test_catalog_release_and_counts():
    catalog = Catalog.model_validate_json((DATA / "onet-31.0.json").read_bytes())
    assert "CC BY 4.0" in catalog.attribution
    assert "USDOL/ETA" in catalog.attribution
    assert {r.code: (r.example_count, len(r.skills), len(r.unmatched))
            for r in catalog.occupations} == {
        "15-1252.00": (430, 25, 405),
        "15-2051.00": (87, 20, 67),
        "15-1254.00": (251, 22, 229),
    }


def test_no_inferred_requirements():
    for profile in load_profiles().values():
        career = profile.as_career()
        assert career.description and career.title == profile.occupation.title
        assert career.optional_skills == [name for s in profile.selections for name in s.options]
        assert check_eligibility(CandidateProfile(), career).status == "no_confirmed_requirements"


def test_software_developer_selections():
    profile = load_profiles()["15-1252.00"]
    assert {item.options: item.weight for item in profile.selections} == {
        ("Python", "Java"): 2, ("SQL",): 2, ("Git",): 2,
        ("Linux",): 1, ("Docker",): 1, ("PostgreSQL", "MySQL"): 1,
    }
    assert sum(item.weight for item in profile.selections) == 9
    assert set(profile.as_career().optional_skills) == {
        "Python", "Java", "SQL", "Git", "Linux", "Docker", "PostgreSQL", "MySQL",
    }


@pytest.mark.parametrize("alternative,error", [
    ("Python", "Duplicate"), ("Git", "Duplicate"), ("NumPy", "evidence"),
])
def test_invalid_alternatives(alternative, error):
    role = load_profiles()["15-1252.00"].occupation
    with pytest.raises(ValidationError, match=error):
        RoleProfile(occupation=role, selections=[
            Decision(skill="Python", alternatives=[alternative], weight=2, rationale="Test"),
            Decision(skill="Git", weight=2, rationale="Test"),
        ])


def test_data_scientist_selections():
    profile = load_profiles()["15-2051.00"]
    assert {item.options: item.weight for item in profile.selections} == {
        ("Python",): 2, ("SQL",): 2, ("pandas",): 2, ("NumPy",): 2,
        ("scikit-learn",): 2, ("Git",): 1,
        ("Power BI", "Excel"): 1, ("TensorFlow", "PyTorch"): 1,
    }
    assert sum(item.weight for item in profile.selections) == 13
    assert not profile.as_career().mandatory_skills


def test_web_developer_selections():
    profile = load_profiles()["15-1254.00"]
    assert {item.options: item.weight for item in profile.selections} == {
        ("HTML",): 2, ("CSS",): 2, ("JavaScript",): 2, ("Git",): 2,
        ("React", "Angular", "Vue.js"): 1, ("TypeScript",): 1,
        ("Node.js", "Django"): 1, ("SQL",): 1,
    }
    assert sum(item.weight for item in profile.selections) == 12
    assert profile.occupation.skills["Angular"] == ["Google Angular"]
    assert profile.occupation.skills["Vue.js"] == ["Vue.js"]
    assert "GitHub" not in profile.as_career().optional_skills


def test_source_labels_are_specific():
    assert source_skill("Structured query language SQL") == "SQL"
    assert source_skill("Oracle Java") == "Java"
    assert source_skill("Microsoft SQL Server") is None
    assert source_skill("JavaScript Object Notation JSON") is None
    assert source_skill("React Native") is None


@pytest.mark.parametrize("weight", [0, -1, 3, True, 1.5, "2"])
def test_invalid_weight(weight):
    with pytest.raises(ValidationError):
        Decision(skill="SQL", weight=weight, rationale="Validation fixture")


def test_require_reason():
    with pytest.raises(ValidationError):
        Decision(skill="SQL", weight=1, rationale="  ")


def test_selection_requires_unique_role_evidence():
    role = load_profiles()["15-1254.00"].occupation
    item = Decision(skill="HTML", weight=1, rationale="Validation fixture")
    assert RoleProfile(occupation=role, selections=[item]).as_career().optional_skills == ["HTML"]
    with pytest.raises(ValidationError, match="Duplicate"):
        RoleProfile(occupation=role, selections=[item, item])
    with pytest.raises(ValidationError, match="evidence"):
        RoleProfile(occupation=role, selections=[
            Decision(skill="NumPy", weight=1, rationale="Validation fixture")
        ])


def test_missing_or_duplicate_role():
    catalog = Catalog.model_validate_json((DATA / "onet-31.0.json").read_bytes())
    for roles in [catalog.occupations[:-1], [catalog.occupations[0]] * 3]:
        with pytest.raises(ValidationError):
            Catalog(release="31.0", attribution=catalog.attribution, occupations=roles)

