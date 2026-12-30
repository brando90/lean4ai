"""Validate raw outputs and save aligned correctness without distributing completions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from analyze_exp14 import ARMS, BENCH, EXP03_FOLLOWUP, EXP04_RUNS, EXP05_RUNS, EXP10_RUNS, EXP13_RUNS, HERE, SEEDS, g2

RESULTS = HERE / "results"
ROOTS = {"base": EXP03_FOLLOWUP, "lean_2M": EXP04_RUNS, "nl_2M": EXP04_RUNS,
         "nl_1M": EXP05_RUNS, "mix_63steps": EXP10_RUNS, "nl_373k_1epoch": EXP13_RUNS,
         "wave2_all167_nlprompt": EXP13_RUNS, **{a: RESULTS / "runs" for a in ARMS}}


def read(path: Path) -> Any:
    return json.loads(path.read_text())


def rows(path: Path, n: int) -> list[dict[str, Any]]:
    records = [json.loads(line) for line in path.read_text().splitlines()]
    if len(records) != n or len({str(r["id"]) for r in records}) != n:
        raise ValueError(f"Missing or duplicate IDs in {path}")
    if any(type(r["correct"]) is not bool for r in records):
        raise ValueError(f"Unfinished grades in {path}")
    return records


def check_aux(summary: dict[str, Any]) -> dict[str, Any]:
    evidence = {}
    gold: dict[str, dict[str, int]] = {}
    for arm, steps, n in zip(ARMS, (63, 63, 11), (2016, 770, 167)):
        for seed in SEEDS:
            key = f"{arm}/seed_{seed}"
            root = RESULTS / "runs" / key
            for flag in ("TRAIN_DONE", "eval_boxed_instruction/CELL_DONE", "eval_mmlu/MMLU_DONE"):
                assert (root / flag).is_file(), (key, flag)
            train = read(root / "train_metrics.json")
            assert (train["arm"], train["seed"], train["global_step"], train["train_rows"]) == (arm, seed, steps, n)
            assert train["model"] == "Qwen/Qwen3-4B-Base"
            counts = {}
            for subset, size in (("abstract_algebra", 100), ("college_mathematics", 100),
                                 ("high_school_mathematics", 270)):
                data = rows(root / "eval_mmlu" / f"preds_mmlu_{subset}.jsonl", size)
                labels = {r["id"]: r["gold_idx"] for r in data}
                assert labels == gold.setdefault(subset, labels)
                assert all(r["correct"] == (r["pred_idx"] == r["gold_idx"]) for r in data)
                k = sum(r["correct"] for r in data)
                assert round(k / size, 6) == summary["mmlu"]["cells"][key][subset]
                counts[subset] = k
            assert round(sum(counts.values()) / 470, 6) == summary["mmlu"]["cells"][key]["pooled"]
            evidence[key] = {"mmlu_correct": counts, "training": train}
    return evidence


def main() -> None:
    summary = read(RESULTS / "exp14_summary.json")
    aux = check_aux(summary)
    audit = read(RESULTS / "exp14c_decontam_audit.json")["corpora"]
    packed = {}
    for b, (benchmark, fname) in BENCH.items():
        expected = 500 if b == "math500" else 1319
        reference = None
        scores = {}
        for arm, root in ROOTS.items():
            scores[arm] = []
            for seed in ((42,) if arm == "base" else SEEDS):
                if seed == 42 and arm in ("lean_2M", "nl_2M"):
                    root_for_seed = EXP03_FOLLOWUP
                else:
                    root_for_seed = root
                path = root_for_seed / arm / f"seed_{seed}" / "eval_boxed_instruction" / fname
                data = rows(path, expected)
                labels = {str(r["id"]): r["gold"] for r in data}
                if reference is None:
                    reference = labels
                assert reference == labels, path
                bits = "".join(str(int(g2.grade_row_v2(r, benchmark)))
                               for r in sorted(data, key=lambda r: str(r["id"])))
                if arm in ARMS:
                    assert bits.count("1") == summary["cells"][f"{arm}/seed_{seed}/{b}"]["correct"]
                scores[arm].append(bits)
        assert reference
        masks = {}
        for width in (8, 13):
            excluded = set().union(*(c["overlaps"][b][f"ngram{width}_ids"] for c in audit.values()))
            assert excluded <= set(reference)
            masks[str(width)] = [i for i, key in enumerate(sorted(reference)) if key in excluded]
            assert len(masks[str(width)]) == summary["decontam_rescore"][b][f"n_union_{width}g_removed"]
        packed[b] = {"scores": scores, "excluded": masks,
                     "id_sha256": hashlib.sha256(json.dumps(sorted(reference)).encode()).hexdigest()}
    for name, obj in (("scores", packed), ("training_mmlu", aux)):
        (RESULTS / f"{name}.json").write_text(json.dumps(obj, indent=2) + "\n")


if __name__ == "__main__":
    main()
