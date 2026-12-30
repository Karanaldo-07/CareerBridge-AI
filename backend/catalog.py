import json
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from .schemas import CareerProfile, Schema, Text
from .skills import ORIGINAL_SKILLS, normalize_skill

DATA = Path(__file__).resolve().parents[1] / "data"
ROLES = {
    "15-1252.00": "Software Developers",
    "15-2051.00": "Data Scientists",
    "15-1254.00": "Web Developers",
}

# Match whole labels to avoid partial SQL matches.
SOURCE_ALIASES = {
    "Cascading style sheets CSS": "CSS",
    "Hypertext markup language HTML": "HTML",
    "Structured query language SQL": "SQL",
    "Microsoft Power BI": "Power BI",
    "Oracle Java": "Java",
}


def source_skill(label: str) -> str | None:
    skill = SOURCE_ALIASES.get(label) or normalize_skill(label)
    return skill if skill in ORIGINAL_SKILLS else None


class Occupation(Schema):
    code: Text
    title: Text
    description: Text
    example_count: int = Field(gt=0)
    skills: dict[Text, list[Text]] = Field(min_length=1)
    unmatched: list[Text]

    @model_validator(mode="after")
    def validate_evidence(self):
        if ROLES.get(self.code) != self.title:
            raise ValueError("Occupation code and title do not match the shortlist")
        labels = list(self.unmatched)
        if any(source_skill(label) for label in labels):
            raise ValueError("Skill dictionary changed. Rebuild the catalog.")
        for skill, examples in self.skills.items():
            if not examples or any(source_skill(name) != skill for name in examples):
                raise ValueError(f"Invalid evidence for {skill}")
            labels.extend(examples)
        if len(labels) != self.example_count or len(labels) != len(set(labels)):
            raise ValueError("Missing or duplicate source examples")
        return self


class Decision(Schema):
    skill: Text
    alternatives: list[Text] = Field(default_factory=list)
    weight: int = Field(ge=1, le=2)
    rationale: Text

    @property
    def options(self) -> tuple[str, ...]:
        return (self.skill, *self.alternatives)


class RoleProfile(Schema):
    occupation: Occupation
    selections: list[Decision]

    @model_validator(mode="after")
    def validate_selections(self):
        skills = [name for item in self.selections for name in item.options]
        if len(skills) != len(set(skills)):
            raise ValueError("Duplicate skill selection")
        if set(skills) - self.occupation.skills.keys():
            raise ValueError("Select only canonical skills with evidence for this role")
        return self

    def as_career(self) -> CareerProfile:
        """Catalog associations imply no job requirements."""
        return CareerProfile(
            title=self.occupation.title,
            description=self.occupation.description,
            optional_skills=[name for item in self.selections for name in item.options],
        )


class Catalog(Schema):
    release: Literal["31.0"]
    attribution: Text
    occupations: list[Occupation]

    @model_validator(mode="after")
    def validate_roles(self):
        if sorted(item.code for item in self.occupations) != sorted(ROLES):
            raise ValueError("Expected each selected occupation exactly once")
        return self


def load_profiles() -> dict[str, RoleProfile]:
    catalog = Catalog.model_validate_json((DATA / "onet-31.0.json").read_bytes())
    selections = json.loads((DATA / "role_selections.json").read_text(encoding="utf-8"))
    if not isinstance(selections, dict) or selections.keys() != ROLES.keys():
        raise ValueError("Participant selection codes must match the catalog")
    return {
        role.code: RoleProfile(occupation=role, selections=selections[role.code])
        for role in catalog.occupations
    }
