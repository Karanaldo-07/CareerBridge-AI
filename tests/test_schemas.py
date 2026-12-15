import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.schemas import CandidateProfile, CareerProfile


def test_synthetic_profiles_round_trip():
    path = Path(__file__).with_name("sample_candidates.json")
    profiles = [CandidateProfile(**row) for row in json.loads(path.read_text("utf-8"))]
    fresher, partial, unknown = profiles
    assert fresher.experience_months == 0
    assert fresher.internships[0].duration_months == 3
    assert fresher.projects[0].skills == ["SQL"]
    assert fresher.certifications == []
    assert partial.experience_months is None
    assert unknown.certifications is None
    assert all(value is None for value in unknown.model_dump().values())
    for profile in profiles:
        assert CandidateProfile.model_validate_json(profile.model_dump_json()) == profile


@pytest.mark.parametrize("value", [-1, True, 1.5, "12"])
def test_invalid_months(value):
    with pytest.raises(ValidationError):
        CandidateProfile(experience_months=value)
    with pytest.raises(ValidationError):
        CareerProfile(title="Analyst", minimum_experience_months=value)


@pytest.mark.parametrize("fields", [
    {"graduation_year": 26},
    {"technical_skills": ["  "]},
    {"technical_skills": ["SQL"], "confirmed_missing_skills": [" sql "]},
    {"internships": [{"title": "Intern", "duration_months": -2}]},
    {"projects": [{"title": ""}]},
    {"experience_montsh": 5},
])
def test_invalid_candidate(fields):
    with pytest.raises(ValidationError):
        CandidateProfile(**fields)


def test_career_without_rules():
    career = CareerProfile(title=" Analyst ")
    assert career.title == "Analyst"
    assert career.minimum_experience_months is None
    assert career.mandatory_skills == career.accepted_qualifications == []


@pytest.mark.parametrize("fields", [
    {"title": " "},
    {"title": "Analyst", "mandatory_skills": ["SQL"], "optional_skills": ["sql"]},
    {"title": "Analyst", "accepted_qualifications": [""]},
])
def test_invalid_career(fields):
    with pytest.raises(ValidationError):
        CareerProfile(**fields)
