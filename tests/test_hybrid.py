import pytest

from backend.catalog import load_profiles
from backend.hybrid import HybridEngine, default_engine
from backend.recommendation import build_role_recommendation
from backend.schemas import CandidateProfile, Project

WEB = "15-1254.00"
DATA = "15-2051.00"
SOFTWARE = "15-1252.00"


def test_complete_score_and_explanation():
    role = load_profiles()[WEB]
    candidate = CandidateProfile(technical_skills=["JS", "HTML", "CSS"])
    report = default_engine().rank(candidate, experience_text=role.occupation.description)
    assert not report["unranked"]
    top = report["ranked"][0]
    assert top["role_code"] == WEB
    assert top["mode"] == "hybrid"
    assert top["skill_points"] == 35
    assert top["text_points"] == pytest.approx(30)
    assert top["compatibility"] == pytest.approx(65)
    assert "websites" in top["overlapping_terms"]
    assert top["explanations"] == build_role_recommendation(candidate, role)["explanations"]
    scores = [row["compatibility"] for row in report["ranked"]]
    assert scores == sorted(scores, reverse=True)


def test_zero_overlap_is_available_and_ties_use_code():
    engine = HybridEngine(list(reversed(load_profiles().values())))
    report = engine.rank(CandidateProfile(technical_skills=[]), experience_text="visualization")
    rows = report["ranked"]
    assert [r["role_code"] for r in rows] == [DATA, SOFTWARE, WEB]
    assert rows[0]["overlapping_terms"] == ["visualization"]
    assert rows[0]["compatibility"] > 0
    assert rows[1]["compatibility"] == rows[2]["compatibility"] == 0
    assert rows[1]["overlapping_terms"] == []


@pytest.mark.parametrize("skills, text, mode", [
    (["Python"], "", "skills_only"),
    ([], "xyzzy", "skills_only"),
    (None, "websites", "text_only"),
    (None, "and the", "unavailable"),
    (["Git"], "websites@example.org https://example.org/data +91 1234567890", "skills_only"),
])
def test_partial_results_never_enter_ranking(skills, text, mode):
    result = default_engine().rank(CandidateProfile(technical_skills=skills), experience_text=text)
    assert not result["ranked"]
    assert len(result["unranked"]) == 3
    for row in result["unranked"]:
        assert row["mode"] == mode
        assert row["compatibility"] is row["skill_points"] is row["text_points"] is None
        assert (row["skill_coverage"] is None) == (skills is None)
        assert (row["text_similarity"] is not None) == (mode == "text_only")


def test_reviewed_project_text_only_and_stable_index():
    engine = default_engine()
    candidate = CandidateProfile(
        technical_skills=["Git"], education=["websites"],
        projects=[Project(title="Example", description="Machine learning", skills=["SQL"])],
    )
    before = candidate.model_dump()
    result = engine.rank(candidate)
    rows = {row["role_code"]: row for row in result["ranked"]}
    data = rows[DATA]
    assert set(data["overlapping_terms"]) == {"machine", "learning"}
    assert data["text_similarity"] > rows[SOFTWARE]["text_similarity"] == 0
    assert data["matched_weight"] == 1
    assert data["skill_points"] == 70 * (1 / 13)
    assert data["compatibility"] == data["skill_points"] + data["text_points"]
    assert all("websites" not in row["overlapping_terms"] for row in result["ranked"])
    engine.rank(CandidateProfile(technical_skills=[]), experience_text="websites")
    assert engine is default_engine()
    assert engine.rank(candidate) == result
    assert candidate.model_dump() == before


def test_mixed_role_availability():
    profiles = load_profiles()
    profiles[DATA].selections = []
    profiles[WEB].occupation.description = "the and"
    engine = HybridEngine(list(profiles.values()))
    report = engine.rank(CandidateProfile(technical_skills=["SQL"]), experience_text="software")
    assert [r["role_code"] for r in report["ranked"]] == [SOFTWARE]
    assert {r["role_code"]: r["mode"] for r in report["unranked"]} == {
        WEB: "skills_only", DATA: "text_only",
    }


def test_empty_vocabulary_falls_back_to_skills():
    role = load_profiles()[WEB]
    role.occupation.description = "the and"
    engine = HybridEngine([role])
    report = engine.rank(CandidateProfile(technical_skills=["HTML"]), experience_text="websites")
    assert report["unranked"][0]["mode"] == "skills_only"


def test_alias_conflicts_need_review():
    candidate = CandidateProfile(technical_skills=["JS"], confirmed_missing_skills=["JavaScript"])
    with pytest.raises(ValueError, match="conflicting"):
        default_engine().rank(candidate, experience_text="websites")


def test_duplicate_role_codes_rejected():
    role = load_profiles()[WEB]
    with pytest.raises(ValueError, match="unique"):
        HybridEngine([role, role])
