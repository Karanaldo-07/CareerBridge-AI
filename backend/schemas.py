"""None means unknown, including for lists."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Months = Annotated[int, Field(ge=0)]


class Schema(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Internship(Schema):
    title: Text
    duration_months: Months | None = None


class Project(Schema):
    title: Text
    description: Text | None = None
    skills: list[Text] | None = None


def skill_key(label: str) -> str:
    # SkillMention uses Schema, so defer the import until validation.
    from .skills import normalize_skill

    return (normalize_skill(label) or label).casefold()


class CandidateProfile(Schema):
    education: list[Text] | None = None
    graduation_year: int | None = Field(default=None, ge=1000, le=9999)
    technical_skills: list[Text] | None = None
    # Missing requires explicit confirmation.
    confirmed_missing_skills: list[Text] | None = None
    experience_months: Months | None = None
    internships: list[Internship] | None = None
    certifications: list[Text] | None = None
    projects: list[Project] | None = None
    preferred_career_paths: list[Text] | None = None

    @model_validator(mode="after")
    def consistent_skills(self):
        known = {skill_key(s) for s in self.technical_skills or []}
        if any(skill_key(s) in known for s in self.confirmed_missing_skills or []):
            raise ValueError("A skill cannot be both present and confirmed missing")
        return self


class CareerProfile(Schema):
    title: Text
    description: Text | None = None
    mandatory_skills: list[Text] = Field(default_factory=list)
    optional_skills: list[Text] = Field(default_factory=list)
    minimum_experience_months: Months | None = None
    accepted_qualifications: list[Text] = Field(default_factory=list)
    requirement_sources: dict[Text, Text] = Field(default_factory=dict)

    @model_validator(mode="after")
    def distinct_skill_groups(self):
        required = {skill_key(s) for s in self.mandatory_skills}
        if any(skill_key(s) in required for s in self.optional_skills):
            raise ValueError("A mandatory skill cannot also be optional")
        return self


class RuleCheck(Schema):
    rule: Text
    outcome: Literal["met", "unmet", "unknown"]
    reason: Text


class EligibilityResult(Schema):
    status: Literal[
        "eligible", "ineligible", "insufficient_information", "no_confirmed_requirements"
    ]
    checks: list[RuleCheck]
