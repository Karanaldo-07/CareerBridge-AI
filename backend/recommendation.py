from .catalog import Decision, RoleProfile
from .schemas import CandidateProfile
from .skills import normalize_skill


def total_role_weight(role: RoleProfile) -> int:
    total_weight = 0

    for selection in role.selections:
        total_weight += selection.weight

    return total_weight


def normalize_candidate_skills(
    candidate: CandidateProfile
) -> set[str] | None:
    if candidate.technical_skills is None:
        return None

    normalized_skills = set()

    for skill in candidate.technical_skills:
        normalized = normalize_skill(skill)

        if normalized is not None:
            normalized_skills.add(normalized)

    return normalized_skills


def match_skill_group(
    candidate_skills: set[str],
    selection: Decision
) -> bool:
    options = set(selection.options)
    matched_skills = candidate_skills.intersection(options)

    return bool(matched_skills)

def matched_role_weight(
    candidate_skills: set[str],
    role: RoleProfile
) -> int:
    matched_weight = 0

    for selection in role.selections:
        if match_skill_group(candidate_skills, selection):
            matched_weight += selection.weight

    return matched_weight


def weighted_skill_coverage(
    candidate: CandidateProfile,
    role: RoleProfile
) -> float | None:
    """Unknown coverage differs from zero."""

    candidate_skills = normalize_candidate_skills(candidate)

    if candidate_skills is None:
        return None

    total_weight = total_role_weight(role)

    if total_weight == 0:
        return None

    matched_weight = matched_role_weight(candidate_skills, role)

    return matched_weight / total_weight


def matched_group_skills(
    candidate_skills: set[str],
    selection: Decision
) -> list[str]:
    options = set(selection.options)

    matched_skills = candidate_skills.intersection(options)

    return sorted(matched_skills)


def skill_group_status(
    candidate_skills: set[str],
    missing_skills: set[str],
    selection: Decision
) -> str:
    if match_skill_group(candidate_skills, selection):
        return "matched"

    options = set(selection.options)

    if options.issubset(missing_skills):
        return "missing"

    return "unconfirmed"


def explain_skill_group(
    candidate_skills: set[str],
    missing_skills: set[str],
    selection: Decision
) -> dict:
    status = skill_group_status(
        candidate_skills, missing_skills, selection
    )

    matched_skills = matched_group_skills(
        candidate_skills, selection
    )

    if status == "matched":
        earned_weight = selection.weight
    else:
        earned_weight = 0

    return {
        "options": list(selection.options),
        "matched_skills": matched_skills,
        "status": status,
        "weight": selection.weight,
        "earned_weight": earned_weight,
        "rationale": selection.rationale
    }

def explain_role_skills(
    candidate_skills: set[str],
    missing_skills: set[str],
    role: RoleProfile
) -> list[dict]:
    explanations = []

    for selection in role.selections:
        explanation = explain_skill_group(
            candidate_skills,
            missing_skills,
            selection
        )

        explanations.append(explanation)

    return explanations


def normalize_missing_skills(
    candidate: CandidateProfile
) -> set[str]:
    normalized_skills = set()

    if candidate.confirmed_missing_skills is None:
        return normalized_skills

    for skill in candidate.confirmed_missing_skills:
        normalized = normalize_skill(skill)

        if normalized is not None:
            normalized_skills.add(normalized)

    return normalized_skills


def build_role_recommendation(
    candidate: CandidateProfile,
    role: RoleProfile
) -> dict:
    candidate_skills = normalize_candidate_skills(candidate)
    missing_skills = normalize_missing_skills(candidate)

    total_weight = total_role_weight(role)
    coverage = weighted_skill_coverage(candidate, role)

    if candidate_skills is None:
        matched_weight = None
        explanation_skills = set()
    else:
        matched_weight = matched_role_weight(candidate_skills, role)
        explanation_skills = candidate_skills

    explanations = explain_role_skills(
        explanation_skills,
        missing_skills,
        role
    )

    return {
    "role_code": role.occupation.code,
    "role_title": role.occupation.title,
    "total_weight": total_weight,
    "matched_weight": matched_weight,
    "skill_coverage": coverage,
    "explanations": explanations
}

def rank_roles(
    candidate: CandidateProfile,
    roles: list[RoleProfile]
) -> list[dict]:
    """Break coverage ties by role code."""

    recommendations = []

    for role in roles:
        recommendation = build_role_recommendation(candidate, role)

        if recommendation["skill_coverage"] is None:
            continue

        recommendations.append(recommendation)

    return sorted(
        recommendations,
        key=lambda recommendation: (
            -recommendation["skill_coverage"],
            recommendation["role_code"]
        )
    )