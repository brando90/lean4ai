"""Aggregate frontier-judge labels (judge/out_<lane>/*.jsonl) into results/judge_summary.json."""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

from diagnose import wilson

BOOL_KEYS = ("worked_computation", "explicit_final_answer", "has_math_error_or_hallucination", "truncated_or_broken")
NUM_KEYS = ("fidelity_1to5", "quality_1to5", "benchmark_skill_overlap_0to2")


def load_lane(d: Path) -> dict[str, dict]:
    labels = {}
    for f in sorted(p for p in d.glob("*.jsonl") if not p.name.startswith("._")):
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip().strip(",")
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "id" in obj:
                labels[obj["id"]] = obj
    return labels


def summarize(labels: dict[str, dict], arm_prefix: str) -> dict:
    items = [v for k, v in labels.items() if k.startswith(arm_prefix)]
    n = len(items)
    out: dict = {"n": n}
    for k in BOOL_KEYS:
        c = sum(1 for v in items if v.get(k) is True)
        out[k] = {"k": c, "share": round(c / n, 4) if n else None, "wilson95": wilson(c, n)}
    for k in NUM_KEYS:
        xs = [float(v[k]) for v in items if isinstance(v.get(k), (int, float))]
        out[k] = {"mean": round(sum(xs) / len(xs), 3) if xs else None, "n": len(xs),
                  "dist": dict(sorted(collections.Counter(int(x) for x in xs).items()))}
    for k in ("task_type", "topic"):
        out[k] = dict(collections.Counter(str(v.get(k)) for v in items).most_common())
    return out


def cohen_kappa(x: list, y: list) -> float | None:
    n = len(x)
    if n == 0:
        return None
    po = sum(1 for i, j in zip(x, y) if i == j) / n
    cats = set(x) | set(y)
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in cats)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else None


def agreement(a: dict[str, dict], b: dict[str, dict], prefix: str = "") -> dict:
    common = sorted(i for i in set(a) & set(b) if i.startswith(prefix))
    res: dict = {"n_common": len(common)}
    for k in BOOL_KEYS + ("task_type",):
        same = sum(1 for i in common if a[i].get(k) == b[i].get(k))
        res[f"{k}_agree"] = round(same / len(common), 4) if common else None
        res[f"{k}_kappa"] = cohen_kappa([a[i].get(k) for i in common], [b[i].get(k) for i in common])
    for k in NUM_KEYS:
        d = [abs(float(a[i][k]) - float(b[i][k])) for i in common
             if isinstance(a[i].get(k), (int, float)) and isinstance(b[i].get(k), (int, float))]
        res[f"{k}_mean_abs_diff"] = round(sum(d) / len(d), 3) if d else None
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge-dir", type=Path, default=Path("judge"))
    ap.add_argument("--out", type=Path, default=Path("results/judge_summary.json"))
    args = ap.parse_args()
    lanes = {d.name.removeprefix("out_"): load_lane(d) for d in sorted(args.judge_dir.glob("out_*")) if d.is_dir()}
    summary: dict = {"label": "frontier-judge labels of training targets, not a benchmark score", "lanes": {}}
    for lane, labels in lanes.items():
        summary["lanes"][lane] = {arm: summarize(labels, pre) for arm, pre in (("lean_unfiltered", "lean-"), ("nl_math_control", "nl_m-"))}
    names = list(lanes)
    if len(names) >= 2:
        x, y = lanes[names[0]], lanes[names[1]]
        summary["agreement"] = {f"{names[0]}_vs_{names[1]}": agreement(x, y),
                                f"{names[0]}_vs_{names[1]}__lean_unfiltered": agreement(x, y, "lean-"),
                                f"{names[0]}_vs_{names[1]}__nl_math_control": agreement(x, y, "nl_m-")}
    args.out.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
