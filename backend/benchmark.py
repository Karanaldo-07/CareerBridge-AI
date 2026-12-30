import argparse
import hashlib
import json
from html import escape
from pathlib import Path

from .catalog import DATA, ROLES
from .evaluate import Case, evaluate
from .schemas import CandidateProfile, Schema, Text
from .skills import ALIASES, ORIGINAL_SKILLS

PROFILES = json.loads((DATA / "synthetic-15.json").read_text(encoding="utf-8"))
VERSION = hashlib.sha256(json.dumps(PROFILES, sort_keys=True).encode()).hexdigest()
IDS = [p["id"] for p in PROFILES]


class Label(Schema):
    id: Text
    expected_skills: list[Text]
    acceptable_roles: list[Text]


class Ballot(Schema):
    version: Text
    labels: list[Label]


def build_cases(ballot: Ballot):
    if ballot.version != VERSION or [row.id for row in ballot.labels] != IDS:
        raise ValueError("Use the current worksheet and include all 15 IDs in order.")
    cases = []
    for row, profile in zip(ballot.labels, PROFILES):
        for values, vocabulary in ((row.expected_skills, ALIASES), (row.acceptable_roles, ROLES)):
            if not values or len(values) != len(set(values)) or not set(values) <= vocabulary.keys():
                raise ValueError(f"Check missing, duplicate or unsupported choices for {row.id}.")
        cases.append(Case(text=profile["text"], experience_text=profile["text"],
                          candidate=CandidateProfile(technical_skills=row.expected_skills),
                          expected_skills=row.expected_skills, acceptable_roles=row.acceptable_roles))
    return cases


def options(name, choices):
    return "".join(f'<label><input type="checkbox" name="{name}" value="{escape(k)}"> {escape(v)}</label>'
                   for k, v in choices.items())


def worksheet():
    skills = options("expected_skills", {s: s for s in sorted(ORIGINAL_SKILLS, key=str.casefold)})
    roles = options("acceptable_roles", ROLES)
    cards = "".join(f'<section id="{p["id"]}"><h2>{p["id"]}</h2><p>{escape(p["text"])}</p>'
                    f'<h3>Skills demonstrated</h3>{skills}<h3>Acceptable roles</h3>{roles}</section>'
                    for p in PROFILES)
    template = (DATA.parent / "docs" / "worksheet-template.html").read_text(encoding="utf-8")
    return template.replace("<!--cards-->", cards).replace("VERSION_ID", VERSION)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("labels", nargs="?", type=Path)
    args = parser.parse_args()
    if not args.labels:
        (DATA.parent / "docs" / "Label-15.html").write_text(worksheet(), encoding="utf-8")
    else:
        ballot = Ballot.model_validate_json(args.labels.read_text(encoding="utf-8-sig"))
        result = evaluate(build_cases(ballot))
        result.update(source="Synthetic benchmark · participant labels", profile_version=VERSION)
        output = DATA / "evaluation.json"
        if output.exists():
            raise SystemExit("Existing evaluation preserved. Archive it before publishing another run.")
        with output.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=2)
