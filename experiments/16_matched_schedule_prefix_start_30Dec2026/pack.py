"""Reduce private raw text to auditable, aligned correctness and missing-answer vectors."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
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


def pack(source: Path, historical: bool, partial: bool = False) -> dict:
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
                if partial and not path.exists():
                    continue
                cells[key] = grade(path, labels, name)
                if historical:
                    assert cells[key]["codes"].replace("?", "0") == previous[task]["scores"][alias][index]
        result[task] = {"id_sha256": digest, "cells": cells}
    return result


def receipts(source: Path, partial: bool = False) -> dict:
    env = json.loads((source / "environment.json").read_text())
    assert (env["model"], env["revision"]) == (MODEL, REV)
    engine = None
    if not partial or (source / "engine.json").exists():
        engine = json.loads((source / "engine.json").read_text())
        assert (engine["model"], engine["revision"]) == (MODEL, REV)
    assert env["pairs_sha256"] == sha(next(ROOT.glob("lean_to*/file_context_roundtrip/pairs_v2_survivors.jsonl")))
    runs = {}
    for seed in SEEDS:
        for arm in "SPL":
            key = f"{arm}{seed}"
            receipt = source / key / "receipt.json"
            if partial and not receipt.exists():
                continue
            info = json.loads(receipt.read_text())
            horizon, steps = (11 if arm == "S" else 60), (60 if arm == "L" else 11)
            assert (info["horizon"], info["arm"], info["seed"]) == (horizon, arm, seed)
            assert info.pop("order") == stream(seed)[:32 * steps]
            assert len(info["trace"]) == steps
            for j, (step, lr, *_) in enumerate(info["trace"]):
                assert step == j + 1 and math.isclose(lr, rate(j, horizon), rel_tol=1e-12, abs_tol=1e-18)
            runs[key] = info
        s, p, l = [runs.get(f"{a}{seed}") for a in "SPL"]
        if p:
            assert s and s["init_sha256"] == p["init_sha256"]
            assert [r[2] for r in s["trace"]] == [r[2] for r in p["trace"]]
        if l:
            assert p and p["init_sha256"] == l["init_sha256"] and p["trace"] == l["trace"][:11]
    assert len({r["adapter_sha256"] for r in runs.values()}) == len(runs)
    assert partial or len(runs) == 9
    return dict(environment=env, engine=engine, runs=runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Historical experiments directory or new runs directory")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--historical", action="store_true")
    group.add_argument("--partial", action="store_true", help="Archive completed cells without running any tests")
    args = parser.parse_args()
    prefix = "historical" if args.historical else "partial" if args.partial else "new"
    data = pack(args.source, args.historical, args.partial)
    if not args.historical:
        info = receipts(args.source, args.partial)
        assert all(k in info["runs"] and info["engine"] for r in data.values() for k in r["cells"])
        name = "partial_receipts.json" if args.partial else "receipts.json"
        (RESULTS / name).write_text(json.dumps(info, indent=2) + "\n")
    (RESULTS / f"{prefix}.json").write_text(json.dumps(data, indent=2) + "\n")
