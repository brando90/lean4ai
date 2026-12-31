"""Reduce private raw text to auditable, aligned correctness and missing-answer vectors."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import sympy  # Load before the per-answer timer in the frozen grader.

from generate import ROOT, TASKS
from train import SEEDS, REV, MODEL, stream, rate

sys.path.insert(0, str(next(ROOT.glob("04_*"))))
import grader_v2 as g2

OLD = {"S": ("14", "wave2_all167_nlprompt_2ep"), "L": ("13", "wave2_all167_nlprompt")}
RESULTS = Path(__file__).parent / "results"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(path: Path, n: int) -> dict[str, dict]:
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    records = {r["id"]: r for r in rows}
    if len(rows) != n or len(records) != n or any(not r["gold"] for r in rows):
        raise ValueError(f"Missing or duplicate data in {path}")
    return records


def grade(path: Path, labels: dict, name: str) -> dict[str, Any]:
    rows = read_rows(path, len(labels))
    if {i: r["gold"] for i, r in rows.items()} != labels:
        raise ValueError(f"ID or label mismatch in {path}")
    categories = []
    for i in sorted(rows):
        raw = rows[i]["pred_raw"]
        assert isinstance(raw, str)
        extracted = g2.em.prediction_answer(raw, name)
        correct = g2.grade_row_v2({"pred_raw": raw, "gold": labels[i]}, name)
        assert not correct or extracted
        categories.append("1" if correct else "0" if extracted else "?")
    return {"sha256": sha(path), "codes": "".join(categories)}


def pack(source: Path, historical: bool) -> dict:
    previous = json.loads(next(ROOT.glob("14_*/results/scores.json")).read_text())
    result = {}
    for task, (name, n) in TASKS.items():
        file = f"preds_{task}.jsonl"
        base = next(ROOT.glob(f"03_*/results/followup/base/seed_42/eval_boxed_instruction/{file}"))
        labels = {i: r["gold"] for i, r in read_rows(base, n).items()}
        digest = hashlib.sha256(json.dumps(sorted(labels)).encode()).hexdigest()
        assert digest == previous[task]["id_sha256"]
        cells = {}
        for arm in ("SL" if historical else "SPL"):
            for index, seed in enumerate(SEEDS):
                key = f"{arm}{seed}"
                path = source / key / file
                if historical:
                    number, alias = OLD[arm]
                    path = next(source.glob(f"{number}_*/results/runs/{alias}/seed_{seed}/eval_boxed_instruction/{file}"))
                cells[key] = grade(path, labels, name)
                if historical:
                    assert cells[key]["codes"].replace("?", "0") == previous[task]["scores"][alias][index]
        result[task] = {"id_sha256": digest, "cells": cells}
    return result


def receipts(source: Path) -> dict:
    env = json.loads((source / "environment.json").read_text())
    engine = json.loads((source / "engine.json").read_text())
    assert env["revision"] == engine["revision"] == REV and env["model"] == engine["model"] == MODEL
    assert env["pairs_sha256"] == sha(next(ROOT.glob("lean_to*/file_context_roundtrip/pairs_v2_survivors.jsonl")))
    runs = {}
    for seed in SEEDS:
        for arm in "SPL":
            key = f"{arm}{seed}"
            info = json.loads((source / key / "receipt.json").read_text())
            horizon, steps = (11 if arm == "S" else 60), (60 if arm == "L" else 11)
            assert (info["horizon"], info["arm"], info["seed"]) == (horizon, arm, seed)
            assert info.pop("order") == stream(seed)[:32 * steps]
            assert [t[:2] for t in info["trace"]] == [[j+1, rate(j, horizon)] for j in range(steps)]
            runs[key] = info
        s, p, l = [runs[f"{a}{seed}"] for a in "SPL"]
        assert s["init_sha256"] == p["init_sha256"] == l["init_sha256"]
        assert p["trace"] == l["trace"][:11]
        assert [r[2] for r in s["trace"]] == [r[2] for r in p["trace"]]
    assert len({r["adapter_sha256"] for r in runs.values()}) == 9
    return dict(environment=env, engine=engine, runs=runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Historical experiments directory or new runs directory")
    parser.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    prefix = "historical" if args.historical else "new"
    if not args.historical:
        (RESULTS / "receipts.json").write_text(json.dumps(receipts(args.source), indent=2) + "\n")
    data = pack(args.source, args.historical)
    (RESULTS / f"{prefix}.json").write_text(json.dumps(data, indent=2) + "\n")
