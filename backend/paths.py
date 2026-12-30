"""Coaching specializations, explicitly separate from source occupations and employer rules."""

import csv
import hashlib
import json
from functools import lru_cache

from pydantic import model_validator

from .catalog import DATA, Decision, load_profiles
from .hybrid import HybridEngine
from .schemas import CareerProfile, Schema, Text
from .skills import ALIASES


class Focus(Schema):
    code: Text
    title: Text
    description: Text
    source_code: Text
    source_title: Text


class PathProfile(Schema):
    occupation: Focus
    selections: list[Decision]

    @model_validator(mode="after")
    def check_groups(self):
        names = [s for item in self.selections for s in item.options]
        if (
            not names
            or len(names) != len(set(names))
            or not set(names) <= ALIASES.keys()
        ):
            raise ValueError("Use distinct canonical skills in each path")
        return self

    def as_career(self):
        return CareerProfile(
            title=self.occupation.title,
            description=self.occupation.description,
            optional_skills=[s for item in self.selections for s in item.options],
        )


@lru_cache(maxsize=1)
def library():
    source = json.loads((DATA / "path-sources.json").read_text(encoding="utf8"))[
        "occupations"
    ]
    paths = load_profiles()
    for line in (DATA / "paths.txt").read_text(encoding="utf8").splitlines():
        title, code, goal, primary, secondary = line.split("|")
        origin = source[code]
        key = title.lower().replace(" ", "-")
        if key in paths:
            raise ValueError("Duplicate path")
        selections = []
        for weight, groups in [(2, primary), (1, secondary)]:
            for group in groups.split(","):
                skill, *others = group.split("~")
                selections.append(
                    Decision(
                        skill=skill,
                        alternatives=others,
                        weight=weight,
                        rationale=(
                            "Core practice" if weight == 2 else "Supporting practice"
                        )
                        + f" for this exercise: {goal}.",
                    )
                )
        paths[key] = PathProfile(
            occupation=Focus(
                code=key,
                title=title,
                source_code=code,
                source_title=origin["title"],
                description=f"{title}. {goal}. " + origin["description"],
            ),
            selections=selections,
        )
    return paths


@lru_cache(maxsize=1)
def expanded_engine():
    return HybridEngine(list(library().values()))


def rebuild():
    from .build_catalog import CREDIT, RAW, SOURCES

    path = RAW / "occupation_data.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCES[path.name][1]:
        raise ValueError("Wrong O*NET release")
    ids = {
        line.split("|")[1]
        for line in (DATA / "paths.txt").read_text(encoding="utf8").splitlines()
    }
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = {
            r["O*NET-SOC Code"]: {"title": r["Title"], "description": r["Description"]}
            for r in csv.DictReader(stream)
            if r["O*NET-SOC Code"] in ids
        }
    if rows.keys() != ids:
        raise ValueError("Missing occupation")
    (DATA / "path-sources.json").write_bytes(
        (
            json.dumps(
                {"credit": CREDIT, "occupations": rows}, ensure_ascii=False, indent=2
            )
            + "\n"
        ).encode()
    )


if __name__ == "__main__":
    rebuild()
    print(len(library()), "paths")
