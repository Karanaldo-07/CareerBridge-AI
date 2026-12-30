import json
import platform
import sys
from pathlib import Path
from statistics import mean, median
from time import perf_counter

import sklearn

from .catalog import DATA, ROLES
from .hybrid import default_engine
from .resume import parse_text
from .schemas import CandidateProfile, Schema, Text
from .skills import ALIASES


class Case(Schema):
    text: Text
    candidate: CandidateProfile
    experience_text: str
    expected_skills: list[Text]
    acceptable_roles: list[Text]


def evaluate(cases: list[Case]):
    engine = default_engine()
    keys = ["skill_coverage", "text_similarity", "compatibility"]
    stats = {key: {"hits": 0, "count": 0} for key in keys}
    latencies = []
    correct = predicted = gold = 0
    for case in cases:
        expected = set(case.expected_skills)
        acceptable = set(case.acceptable_roles)
        if (
            not expected <= ALIASES.keys()
            or not acceptable
            or not acceptable <= ROLES.keys()
        ):
            raise ValueError(
                "Use canonical skills and at least one valid occupation code"
            )
        found = set(parse_text(case.text).technical_skills or [])
        correct += len(found & expected)
        predicted += len(found)
        gold += len(expected)
        start = perf_counter()
        result = engine.rank(case.candidate, experience_text=case.experience_text)
        latencies.append((perf_counter() - start) * 1000)
        # Compare all methods on the same profiles.
        if len(result["ranked"]) != len(ROLES):
            continue
        for key in keys:
            first = min(result["ranked"], key=lambda r: (-r[key], r["role_code"]))
            stats[key]["count"] += 1
            stats[key]["hits"] += int(first["role_code"] in acceptable)
    return {
        "samples": len(cases),
        "top1": stats,
        "correct": correct,
        "predicted": predicted,
        "gold": gold,
        "precision": correct / predicted if predicted else None,
        "recall": correct / gold if gold else None,
        "f1": 2 * correct / (predicted + gold) if predicted + gold else None,
        "median_ms": median(latencies) if latencies else None,
        "mean_ms": mean(latencies) if latencies else None,
        "cpu": platform.processor() or platform.machine(),
        "version": f"Python {platform.python_version()} · scikit-learn {sklearn.__version__} · O*NET 31.0 · 70/30",
    }


if __name__ == "__main__":
    rows = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    metrics = evaluate([Case.model_validate(row) for row in rows])
    try:
        with (DATA / "evaluation.json").open("x", encoding="utf-8") as output:
            json.dump(metrics, output, indent=2)
    except FileExistsError:
        raise SystemExit(
            "Existing evaluation preserved. Archive it before another run."
        ) from None
