from .schemas import (
    CandidateProfile,
    CareerProfile,
    EligibilityResult,
    RuleCheck,
    skill_key,
)


def check_eligibility(
    candidate: CandidateProfile, career: CareerProfile
) -> EligibilityResult:
    checks = []

    if (
        not career.mandatory_skills
        and career.minimum_experience_months is None
        and not career.accepted_qualifications
    ):
        return EligibilityResult(status="no_confirmed_requirements", checks=checks)

    if career.minimum_experience_months is not None:
        if candidate.experience_months is None:
            outcome = "unknown"
            reason = f"Required {career.minimum_experience_months} months, candidate experience is unavailable  "

        elif candidate.experience_months >= career.minimum_experience_months:
            outcome = "met"
            reason = f"Required {career.minimum_experience_months} months, candidate has {candidate.experience_months} months "

        else:
            outcome = "unmet"
            reason = f"Required {career.minimum_experience_months} months, candidate has {candidate.experience_months} months "

        rulecheck = RuleCheck(rule="experience", outcome=outcome, reason=reason)
        checks.append(rulecheck)

    known_skills = set()
    missing_skills = set()
    required_skills = set()

    for skill in candidate.technical_skills or []:
        known_skills.add(skill_key(skill))

    for m_skill in candidate.confirmed_missing_skills or []:
        missing_skills.add(skill_key(m_skill))

    for r_skill in career.mandatory_skills:
        required_skills.add(skill_key(r_skill))

    for skill in sorted(required_skills):
        if skill in known_skills:
            outcome = "met"
            reason = "You confirmed this skill."

        elif skill in missing_skills:
            outcome = "unmet"
            reason = "You marked this skill as missing."

        else:
            outcome = "unknown"
            reason = "Review this skill before relying on the result."

        rulecheck = RuleCheck(rule=f"skill:{skill}", outcome=outcome, reason=reason)
        checks.append(rulecheck)

    if career.accepted_qualifications:
        if candidate.education is None:
            outcome = "unknown"
            reason = "Candidate education information is unavailable."
        else:
            candidate_qualification = set()
            accepted_qualification = set()
            for qualification in candidate.education or []:
                candidate_qualification.add(qualification.casefold())

            for qualification in career.accepted_qualifications or []:
                accepted_qualification.add(qualification.casefold())

            common_qualifications = candidate_qualification & accepted_qualification

            if common_qualifications:
                outcome = "met"
                reason = "A confirmed qualification matches the accepted list."
            else:
                outcome = "unmet"
                reason = "No exact match in the reviewed qualifications. Check equivalent degree names manually."

        rulecheck = RuleCheck(rule="education", outcome=outcome, reason=reason)
        checks.append(rulecheck)

    if any(check.outcome == "unmet" for check in checks):
        status = "ineligible"

    elif any(check.outcome == "unknown" for check in checks):
        status = "insufficient_information"

    else:
        status = "eligible"

    return EligibilityResult(
        status=status,
        checks=checks,
    )
