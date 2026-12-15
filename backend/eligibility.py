from .schemas import CandidateProfile, CareerProfile, EligibilityResult , RuleCheck


def check_eligibility(candidate: CandidateProfile, career: CareerProfile) -> EligibilityResult:
    checks = []

    if not career.mandatory_skills and career.minimum_experience_months is None and not career.accepted_qualifications :
        return EligibilityResult(
    status="no_confirmed_requirements",
    checks=checks
)
    
    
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

        rulecheck = RuleCheck(rule = "experience" ,outcome = outcome, reason = reason)
        checks.append(rulecheck)

    known_skills = set() 
    missing_skills = set()
    required_skills = set()

    

    for skill in candidate.technical_skills or []:
        known_skills.add(skill.casefold())

    for m_skill in candidate.confirmed_missing_skills or []:
        missing_skills.add(m_skill.casefold())
    
    for r_skill in career.mandatory_skills :
        required_skills.add(r_skill.casefold())
        
    for skill in sorted(required_skills):
        if skill in known_skills:
            outcome = "met"
            reason = f"{skill} is Confirmed present"

        elif skill in missing_skills:
            outcome = "unmet"
            reason = f"{skill} is Confirmed missing"

        else:
            outcome = "unknown"
            reason = "No confirmed evidence"

        rulecheck = RuleCheck(rule = f"skill:{skill}",outcome = outcome,reason = reason)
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

            comman_qualifications = candidate_qualification & accepted_qualification

            if comman_qualifications:
                outcome = "met"
                reason = "Candidate contains required qualification."
            else:
                outcome = "unmet"
                reason = "Candidate does not have an accepted qualification."

        rulecheck = RuleCheck(rule = "education",outcome=outcome,reason = reason)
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