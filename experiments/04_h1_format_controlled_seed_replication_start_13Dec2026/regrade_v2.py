"""Regrade saved predictions with Exp 01 grader (v1) and grader v2; report counts and every flip.

Usage: python regrade_v2.py --glob '<pattern for preds_*.jsonl>' --out results/regrade_v1_v2.json
Benchmark score; no Lean check; no DT.
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grader_v2 as g2  # noqa: E402

em = g2.em


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", action="append", required=True)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    paths = sorted({p for pat in a.glob for p in glob.glob(pat, recursive=True)})
    out = {"label": "benchmark score; v1 = Exp 01 grader, v2 = grader_v2 (tuple/percent aware)", "files": {}}
    for p in paths:
        path = Path(p)
        bench = em.benchmark_for_path(path)
        rows = em.load_saved_rows(path)
        n = len(rows)
        v1 = [bool(em.grade_saved_row(r, bench).get("correct")) for r in rows]
        v2 = [g2.grade_row_v2(r, bench) for r in rows]
        flips = [{"id": r["id"], "gold": r.get("gold"), "pred_answer": em.prediction_answer(r.get("pred_raw") or "", bench), "v1": x, "v2": y}
                 for r, x, y in zip(rows, v1, v2) if x != y]
        key = str(path.resolve().relative_to(a.root.resolve())) if str(path.resolve()).startswith(str(a.root.resolve())) else p
        out["files"][key] = {"benchmark": bench, "n": n, "v1_correct": sum(v1), "v2_correct": sum(v2),
                             "v1_acc": round(sum(v1) / n, 4), "v2_acc": round(sum(v2) / n, 4), "flips": flips}
        print(f"{key}: n={n} v1={sum(v1)} v2={sum(v2)} flips={len(flips)}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
