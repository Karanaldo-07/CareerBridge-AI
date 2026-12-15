import pytest

from backend.eligibility import check_eligibility
from backend.schemas import CandidateProfile, CareerProfile, EligibilityResult

REQUIREMENTS = {
    "mandatory_skills": ["SQL"],
    "accepted_qualifications": ["B.Tech", "B.Sc"],
    "minimum_experience_months": 12,
}


@pytest.mark.parametrize("facts, rules, status, outcomes", [
    pytest.param(
        {"education": ["b.sc"], "technical_skills": ["sql"], "experience_months": 12},
        REQUIREMENTS, "eligible",
        {"skill:sql": "met", "experience": "met", "education": "met"}, id="all-met"),
    pytest.param(
        {"confirmed_missing_skills": ["SQL"]}, {"mandatory_skills": ["SQL"]},
        "ineligible", {"skill:sql": "unmet"}, id="confirmed-missing-skill"),
    pytest.param(
        {"experience_months": 11}, {"minimum_experience_months": 12},
        "ineligible", {"experience": "unmet"}, id="below-minimum"),
    pytest.param(
        {"education": ["Diploma"]}, {"accepted_qualifications": ["B.Tech"]},
        "ineligible", {"education": "unmet"}, id="unsupported-qualification"),
    pytest.param(
        {}, REQUIREMENTS, "insufficient_information",
        {"skill:sql": "unknown", "experience": "unknown", "education": "unknown"},
        id="unknown-facts"),
    pytest.param(
        {"experience_months": 0}, {"minimum_experience_months": 0},
        "eligible", {"experience": "met"}, id="fresher"),
    pytest.param(
        {"education": [], "experience_months": 0, "confirmed_missing_skills": ["SQL"]},
        REQUIREMENTS, "ineligible",
        {"skill:sql": "unmet", "experience": "unmet", "education": "unmet"},
        id="multiple-failures"),
    pytest.param(
        {"technical_skills": ["SQL"], "confirmed_missing_skills": ["Excel"]},
        {"mandatory_skills": ["SQL"], "optional_skills": ["Excel"]},
        "eligible", {"skill:sql": "met"}, id="ignore-optional"),
    pytest.param(
        {"technical_skills": ["Python"]}, {"mandatory_skills": ["Python", "SQL"]},
        "insufficient_information", {"skill:python": "met", "skill:sql": "unknown"},
        id="unmentioned-skill"),
    pytest.param(
        {"experience_months": 2}, REQUIREMENTS, "ineligible",
        {"skill:sql": "unknown", "experience": "unmet", "education": "unknown"},
        id="failure-and-unknown"),
    pytest.param(
        {"experience_months": 0}, {"optional_skills": ["SQL"]},
        "no_confirmed_requirements", {}, id="no-rules"),
    pytest.param(
        {"experience_months": 13}, {"minimum_experience_months": 12},
        "eligible", {"experience": "met"}, id="above-minimum"),
    pytest.param(
        {"technical_skills": ["C++"]}, {"mandatory_skills": ["C++", "c++"]},
        "eligible", {"skill:c++": "met"}, id="distinct-skills"),
])
def test_eligibility(facts, rules, status, outcomes):
    candidate = CandidateProfile(**facts)
    career = CareerProfile(title="Synthetic role", **rules)
    result = check_eligibility(candidate, career)
    assert isinstance(result, EligibilityResult)
    assert result.status == status
    assert len(result.checks) == len(outcomes)
    assert {check.rule: check.outcome for check in result.checks} == outcomes
    assert all(check.reason.strip() for check in result.checks)
    assert result == check_eligibility(candidate, career)
