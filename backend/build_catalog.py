import csv
import hashlib
from pathlib import Path

from .catalog import DATA, ROLES, Catalog, Occupation, source_skill

RAW = DATA / "raw" / "31.0"
SOURCES = {
    "occupation_data.csv": (1016, "a09eae1d6609686e44e05b7290993a1c8b523d8ca224bc0eedc194c855c3ee02"),
    "software_skills.csv": (31821, "6aabb96b464288db849580e6510530efff3f80e25dde2bb23f1fc36bb526b016"),
}
CREDIT = (
    "Adapted from the O*NET® 31.0 Database (https://www.onetcenter.org/database.html), "
    "U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), "
    "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). CareerBridge AI "
    "selected occupations, joined examples and normalized labels. USDOL/ETA has "
    "not approved, endorsed or tested these changes. O*NET® is a USDOL/ETA trademark."
)


def selected_rows(path: Path):
    count, digest = SOURCES[path.name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected checksum for {path.name}. Verify the release.")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        total = 0
        for row in rows:
            total += 1
            code = row["O*NET-SOC Code"]
            if code in ROLES:
                if row["Title"] != ROLES[code]:
                    raise ValueError(f"Unexpected source title for {code}")
                yield code, row
        if total != count:
            raise ValueError(f"Unexpected row count for {path.name}")


def build_catalog() -> Catalog:
    descriptions = {}
    for code, row in selected_rows(RAW / "occupation_data.csv"):
        if code in descriptions:
            raise ValueError(f"Duplicate occupation {code}")
        descriptions[code] = row["Description"]
    if descriptions.keys() != ROLES.keys():
        raise ValueError("Missing selected occupation")

    examples = {code: [] for code in ROLES}
    for code, row in selected_rows(RAW / "software_skills.csv"):
        examples[code].append(row["Workplace Example"])

    occupations = []
    for code, title in ROLES.items():
        skills = {}
        unmatched = []
        for label in sorted(examples[code]):
            skill = source_skill(label)
            if skill is None:
                unmatched.append(label)
            else:
                skills.setdefault(skill, []).append(label)
        occupations.append(Occupation(
            code=code, title=title, description=descriptions[code],
            example_count=len(examples[code]), skills=skills, unmatched=unmatched,
        ))
    return Catalog(release="31.0", attribution=CREDIT, occupations=occupations)


if __name__ == "__main__":
    catalog = build_catalog()
    (DATA / "onet-31.0.json").write_bytes((catalog.model_dump_json(indent=2) + "\n").encode())
    for role in catalog.occupations:
        print(role.code, role.title, len(role.skills), "skills,", len(role.unmatched), "unmatched")

