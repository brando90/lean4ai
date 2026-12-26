"""Deterministic structural & stub-leak audit of the Mathlib v4.35.0 round-trip pilot (n=200).

Stratifies Lean-checked round-trip survival (tier1/tier2 vs fail/timeout/uncompiled) by:
  1. Truncated `def ... :=` stub exposure in `file_context` (two-sided Fisher exact test)
  2. Round-1 direct survival vs Round-2 compiler-error repair
  3. Writer `possible_uncertainties_v2` prevalence in survivors vs non-survivors
  4. Totalized-convention exposure (`Nat` subtraction `-`, `/`, `⁻¹`, `Preorder`, `Subsingleton`)
  5. Top-level Mathlib area distribution

Also exports a deterministic blinded stratified sample of n=30 survivors (15 stub-exposed,
15 stub-free, seed 42) for dual-model semantic/proof error auditing (`reading`).
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

STUB_RE = re.compile(r"(?m)^\s*(?:noncomputable\s+|protected\s+|private\s+|abbrev\s+)*def\s+\S[^\n]*:=\s*$")
NAT_SUB_RE = re.compile(r"(?:\bℕ\b|\bNat\b)[\s\S]{0,120}-")
DIV_INV_RE = re.compile(r"(?:⁻¹|/\s*[a-zA-Z0-9_(])")
PREORDER_RE = re.compile(r"\bPreorder\b")
SUBSINGLETON_RE = re.compile(r"\bSubsingleton\b")


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    d = 1.0 + z * z / n
    c = (p + z * z / (2.0 * n)) / d
    h = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher test for 2x2 table [[a, b], [c, d]]."""
    r1, r2 = a + b, c + d
    c1, n = a + c, a + b + c + d

    def hypergeom(x: int) -> float:
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)

    p_obs = hypergeom(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    p_val = sum(hypergeom(x) for x in range(lo, hi + 1) if hypergeom(x) <= p_obs + 1e-12)
    return min(1.0, p_val)


def has_truncated_def_stub(context: str) -> bool:
    return bool(STUB_RE.search(context))


def has_uncertainty(val: Any) -> bool:
    if val is None:
        return False
    if isinstance(val, list):
        return any(str(x).strip() and str(x).strip().lower() not in {"none", "n/a", "null"} for x in val)
    s = str(val).strip()
    return bool(s) and s.lower() not in {"none", "n/a", "null", "[]"}


def mathlib_area(module: str) -> str:
    parts = [p for p in module.split(".") if p]
    if len(parts) >= 2 and parts[0] == "Mathlib":
        return parts[1]
    return parts[0] if parts else "Unknown"


def run_audit(pilot_dir: Path, out_dir: Path, sample_seed: int = 42, per_stratum: int = 15) -> dict[str, Any]:
    fc_dir = pilot_dir / "file_context_roundtrip"
    extracts_list = json.loads((fc_dir / "file_context_extracts.json").read_text(encoding="utf-8"))
    extracts = {str(x["id"]): str(x.get("context", "")) for x in extracts_list}
    pairs = [json.loads(l) for l in (fc_dir / "pairs_v2.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    status_map = json.loads((fc_dir / "roundtrip_status.json").read_text(encoding="utf-8"))

    assert len(pairs) == 200, f"Expected 200 pairs, got {len(pairs)}"

    rows: list[dict[str, Any]] = []
    for p in pairs:
        pid = str(p["id"])
        st_rec = status_map[pid]
        st = str(st_rec["status"])
        rnd = int(st_rec.get("round", p.get("roundtrip_round", 1)))
        ctx = extracts.get(pid, "")
        stub = has_truncated_def_stub(ctx)
        surv = st in {"tier1", "tier2"}
        unc = has_uncertainty(p.get("possible_uncertainties_v2"))
        lean_stmt = str(p.get("lean_statement", ""))
        area = mathlib_area(str(p.get("module", "")))
        rows.append(
            {
                "id": pid,
                "status": st,
                "survived": surv,
                "round": rnd,
                "stub_exposed": stub,
                "has_uncertainty": unc,
                "area": area,
                "nat_sub": bool(NAT_SUB_RE.search(lean_stmt)),
                "div_inv": bool(DIV_INV_RE.search(lean_stmt)),
                "preorder": bool(PREORDER_RE.search(lean_stmt)),
                "subsingleton": bool(SUBSINGLETON_RE.search(lean_stmt)),
                "pair": p,
            }
        )

    status_counts = Counter(r["status"] for r in rows)
    total_surv = sum(r["survived"] for r in rows)

    def stratum_stats(sub: list[dict[str, Any]]) -> dict[str, Any]:
        n = len(sub)
        surv = sum(r["survived"] for r in sub)
        t1 = sum(r["status"] == "tier1" for r in sub)
        t2 = sum(r["status"] == "tier2" for r in sub)
        r1 = sum(r["survived"] and r["round"] == 1 for r in sub)
        r2 = sum(r["survived"] and r["round"] == 2 for r in sub)
        unc_all = sum(r["has_uncertainty"] for r in sub)
        unc_surv = sum(r["has_uncertainty"] and r["survived"] for r in sub)
        return {
            "n": n,
            "survived": surv,
            "survival_rate": round(surv / n, 4) if n else 0.0,
            "wilson95": wilson_ci(surv, n),
            "tier1": t1,
            "tier2": t2,
            "round1_survived": r1,
            "round2_repaired_survived": r2,
            "uncertainty_all": unc_all,
            "uncertainty_among_survivors": unc_surv,
            "uncertainty_rate_among_survivors": round(unc_surv / surv, 4) if surv else 0.0,
        }

    stub_yes = [r for r in rows if r["stub_exposed"]]
    stub_no = [r for r in rows if not r["stub_exposed"]]
    a = sum(r["survived"] for r in stub_yes)
    b = len(stub_yes) - a
    c = sum(r["survived"] for r in stub_no)
    d = len(stub_no) - c
    fisher_stub_p = fisher_exact_two_sided(a, b, c, d)

    t1_yes = sum(r["status"] == "tier1" for r in stub_yes)
    t1_no = sum(r["status"] == "tier1" for r in stub_no)
    fisher_t1_p = fisher_exact_two_sided(t1_yes, len(stub_yes) - t1_yes, t1_no, len(stub_no) - t1_no)

    # Uncertainty vs survival 2x2
    u_surv = sum(r["has_uncertainty"] and r["survived"] for r in rows)
    u_fail = sum(r["has_uncertainty"] and not r["survived"] for r in rows)
    nu_surv = sum((not r["has_uncertainty"]) and r["survived"] for r in rows)
    nu_fail = sum((not r["has_uncertainty"]) and (not r["survived"]) for r in rows)
    fisher_unc_p = fisher_exact_two_sided(u_surv, u_fail, nu_surv, nu_fail)

    # Area breakdown
    by_area: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_area[r["area"]].append(r)
    area_table = {
        k: {
            "n": len(v),
            "survived": sum(x["survived"] for x in v),
            "survival_rate": round(sum(x["survived"] for x in v) / len(v), 4),
            "stub_exposed": sum(x["stub_exposed"] for x in v),
        }
        for k, v in sorted(by_area.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    }

    # Totalized-convention prevalence
    conv = {}
    for key in ("nat_sub", "div_inv", "preorder", "subsingleton"):
        sub_all = [r for r in rows if r[key]]
        sub_surv = [r for r in sub_all if r["survived"]]
        conv[key] = {
            "n_all": len(sub_all),
            "share_all": round(len(sub_all) / len(rows), 4),
            "n_survived": len(sub_surv),
            "survival_rate": round(len(sub_surv) / len(sub_all), 4) if sub_all else 0.0,
        }

    # Stratified blinded sample of n=30 survivors (15 stub-exposed, 15 stub-free)
    rng = random.Random(sample_seed)
    surv_stub_yes = sorted([r for r in stub_yes if r["survived"]], key=lambda x: x["id"])
    surv_stub_no = sorted([r for r in stub_no if r["survived"]], key=lambda x: x["id"])
    chosen = rng.sample(surv_stub_yes, per_stratum) + rng.sample(surv_stub_no, per_stratum)
    rng.shuffle(chosen)

    out_dir.mkdir(parents=True, exist_ok=True)
    blinded_items = []
    key_items = []
    for idx, r in enumerate(chosen, 1):
        p = r["pair"]
        blinded_items.append(
            {
                "audit_id": f"A{idx:02d}",
                "mathlib_decl": p.get("mathlib_decl", ""),
                "module": p.get("module", ""),
                "lean_statement": p.get("lean_statement", ""),
                "theorem_in_words": p.get("theorem_in_words_v2", ""),
                "informal_proof": p.get("faithful_informal_proof", ""),
            }
        )
        key_items.append(
            {
                "audit_id": f"A{idx:02d}",
                "pilot_id": r["id"],
                "stub_exposed": r["stub_exposed"],
                "status": r["status"],
                "round": r["round"],
                "has_uncertainty": r["has_uncertainty"],
                "area": r["area"],
            }
        )
    (out_dir / "blinded_survivor_sample_30.jsonl").write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in blinded_items) + "\n", encoding="utf-8"
    )
    (out_dir / "blinded_survivor_key_30.json").write_text(json.dumps(key_items, indent=2) + "\n", encoding="utf-8")

    summary = {
        "label": "Lean-checked structural stratification of Mathlib v4.35.0 round-trip pilot (n=200; no DT)",
        "overall": {
            "n": len(rows),
            "status_counts": dict(status_counts),
            "survived": total_surv,
            "survival_rate": round(total_surv / len(rows), 4),
            "wilson95": wilson_ci(total_surv, len(rows)),
            "round1_survived": sum(r["survived"] and r["round"] == 1 for r in rows),
            "round2_repaired_survived": sum(r["survived"] and r["round"] == 2 for r in rows),
            "round2_attempted_total": sum(r["round"] == 2 for r in rows),
            "uncertainty_among_survivors": u_surv,
            "uncertainty_rate_among_survivors": round(u_surv / total_surv, 4),
            "uncertainty_among_non_survivors": u_fail,
            "uncertainty_vs_survival_fisher_p": round(fisher_unc_p, 6),
        },
        "stub_stratification": {
            "stub_exposed": stratum_stats(stub_yes),
            "stub_free": stratum_stats(stub_no),
            "survival_diff_exposed_minus_free": round((a / len(stub_yes)) - (c / len(stub_no)), 4),
            "fisher_exact_survival_p": round(fisher_stub_p, 6),
            "tier1_diff_exposed_minus_free": round((t1_yes / len(stub_yes)) - (t1_no / len(stub_no)), 4),
            "fisher_exact_tier1_p": round(fisher_t1_p, 6),
        },
        "totalized_conventions": conv,
        "by_mathlib_area": area_table,
        "blinded_audit_sample": {
            "seed": sample_seed,
            "n_total": len(chosen),
            "n_stub_exposed": per_stratum,
            "n_stub_free": per_stratum,
        },
    }
    (out_dir / "roundtrip_structural_audit.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--pilot-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "lean_to_nl_modern_pilot_2026",
    )
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "results",
    )
    args = ap.parse_args()
    summary = run_audit(args.pilot_dir, args.out_dir)
    print(json.dumps(summary["overall"], indent=2))
    print(json.dumps(summary["stub_stratification"], indent=2))
    print(json.dumps(summary["totalized_conventions"], indent=2))


if __name__ == "__main__":
    main()
