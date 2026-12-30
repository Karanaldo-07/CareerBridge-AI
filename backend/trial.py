"""Offline, synthetic single-label top-1 comparison. No network access."""

import argparse
import json
import statistics
import time
from pathlib import Path

import numpy as np

from .catalog import DATA
from .paths import expanded_engine, library
from .resume import parse_text
from .schemas import CandidateProfile


def cases(split):
    return [
        row.split("|")
        for row in (DATA / f"{split}.tsv").read_text(encoding="utf8").splitlines()
    ]


def encoder(path, cls):
    import onnxruntime as ort
    from tokenizers import Tokenizer

    tok = Tokenizer.from_file(str(path / "tokenizer.json"))
    tok.no_padding()
    tok.enable_truncation(max_length=256)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(path / "model.onnx"), opts, providers=["CPUExecutionProvider"]
    )

    def encode(text):
        seq = tok.encode(text)
        inputs = {
            "input_ids": seq.ids,
            "attention_mask": seq.attention_mask,
            "token_type_ids": seq.type_ids,
        }
        out = session.run(
            None,
            {
                i.name: np.array([inputs[i.name]], dtype=np.int64)
                for i in session.get_inputs()
            },
        )[0][0]
        vec = out[0] if cls else out.mean(axis=0)
        return vec / np.linalg.norm(vec)

    return encode


def evaluate(split, models=()):
    roles = library()
    engine = expanded_engine()
    encoded = {}
    for name, path in models:
        fn = encoder(path, name == "BGE")
        encoded[name] = (
            fn,
            np.stack([fn(r.occupation.description) for r in roles.values()]),
        )
    hits = {}
    latencies = {}
    tp = guessed = truth = 0
    rows = cases(split)
    for target, labels, text in rows:
        d = parse_text(text)
        known = set(d.technical_skills or []) - set(d.review_skills)
        expected = set(filter(None, labels.split(",")))
        tp += len(known & expected)
        guessed += len(known)
        truth += len(expected)
        start = time.perf_counter()
        ranked = engine.rank(
            CandidateProfile(technical_skills=sorted(known)), experience_text=text
        )
        latencies.setdefault("lexical_rank", []).append(
            1000 * (time.perf_counter() - start)
        )
        by_id = {r["role_code"]: r for r in ranked["ranked"] + ranked["unranked"]}
        skills = np.array([by_id[k]["skill_coverage"] for k in roles])
        lexical = np.array([by_id[k]["text_similarity"] for k in roles])
        scores = {
            "skills": skills,
            "tfidf": lexical,
            "current": [by_id[k]["compatibility"] for k in roles],
        }
        for name, (fn, matrix) in encoded.items():
            start = time.perf_counter()
            sims = matrix @ fn(text)
            latencies.setdefault(name + "_query", []).append(
                1000 * (time.perf_counter() - start)
            )
            scores[name] = sims
            scores[name + "_70_30"] = 0.7 * skills + 0.3 * np.clip(sims, 0, 1)
        for name, values in scores.items():
            counts = hits.setdefault(name, {"correct": 0, "ranked": 0})
            picks = sorted(
                (-v, k) for k, v in zip(roles, values, strict=True) if v is not None
            )
            if picks:
                counts["ranked"] += 1
                counts["correct"] += int(roles[picks[0][1]].occupation.title == target)
    return {
        "split": split,
        "count": len(rows),
        "true_positive": tp,
        "predicted": guessed,
        "labels": truth,
        "precision": tp / guessed,
        "recall": tp / truth,
        "f1": 2 * tp / (guessed + truth),
        "top1": hits,
        "median_ms": {k: round(statistics.median(v), 3) for k, v in latencies.items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", type=Path, nargs=2, metavar=("MINILM", "BGE"))
    args = parser.parse_args()
    models = (
        list(zip(["MiniLM", "BGE"], args.models, strict=True)) if args.models else []
    )
    for split in ("dev", "eval", "challenge"):
        print(json.dumps(evaluate(split, models), indent=2))

