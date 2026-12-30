"""Fail closed if the offline report contains individual data or invalid counts."""

from typing import Literal

from pydantic import Field, model_validator

from .schemas import Schema

Method = Literal["skill_coverage", "text_similarity", "compatibility"]


class Count(Schema):
    hits: int = Field(ge=0)
    count: int = Field(ge=0)


class Aggregate(Schema):
    samples: int = Field(ge=0)
    top1: dict[Method, Count] = Field(min_length=3)
    correct: int = Field(ge=0)
    predicted: int = Field(ge=0)
    gold: int = Field(ge=0)
    precision: float | None = Field(ge=0, le=1, allow_inf_nan=False)
    recall: float | None = Field(ge=0, le=1, allow_inf_nan=False)
    f1: float | None = Field(ge=0, le=1, allow_inf_nan=False)
    median_ms: float | None = Field(ge=0, allow_inf_nan=False)
    mean_ms: float | None = Field(ge=0, allow_inf_nan=False)
    cpu: str = Field(max_length=256)
    version: str = Field(max_length=256)
    source: Literal["Synthetic benchmark · participant labels"] | None = None
    profile_version: str | None = Field(default=None, pattern="^[a-f0-9]{64}$")

    @model_validator(mode="after")
    def check_counts(self):
        if any(not r.hits <= r.count <= self.samples for r in self.top1.values()):
            raise ValueError("Inconsistent ranking totals")
        if self.correct > min(self.predicted, self.gold):
            raise ValueError("Inconsistent skill totals")
        return self
