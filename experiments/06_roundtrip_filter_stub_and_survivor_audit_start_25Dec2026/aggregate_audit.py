"""Aggregate Exp 06 blinded dual-model survivor audit (agy + codex, n=30).

Computes per-judge statement-faithfulness & proof-validity rates, Wilson 95% CIs,
stub-exposed vs stub-free breakdown, and inter-rater Cohen's kappa.
All judge outputs are explicitly labeled `reading` (not Lean-checked).
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    d = 1.0 + z * z / n
    c = (p + z * z / (2.0 * n)) / d
    h = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / d
    return [round(max(0.0, c - h), 4), round(min(1.0, c + h), 4)]


def cohen_kappa(a: list[bool], b: list[bool]) -> float:
    assert len(a) == len(b) and len(a) > 0
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa1 = sum(a) / n
    pb1 = sum(b) / n
    pe = pa1 * pb1 + (1.0 - pa1) * (1.0 - pb1)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if po == 1.0 else 0.0
    return round((po - pe) / (1.0 - pe), 4)


def parse_jsonl_from_raw(path: Path) -> dict[str, dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    out: dict[str, dict[str, Any]] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.search(r"\{.*\}", line)
        if not m:
            continue
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        if "audit_id" in obj and "statement_faithful" in obj and "proof_valid" in obj:
            out[str(obj["audit_id"])] = {
                "audit_id": str(obj["audit_id"]),
                "statement_faithful": bool(obj["statement_faithful"]),
                "proof_valid": bool(obj["proof_valid"]),
                "failure_mode": str(obj.get("failure_mode", "other")),
                "note": str(obj.get("note", "")),
            }
    return out


def summarize_judge(rows: dict[str, dict[str, Any]], key_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    ids = sorted(key_map.keys())
    n = len(ids)
    sf_err = [i for i in ids if not rows[i]["statement_faithful"]]
    pv_err = [i for i in ids if not rows[i]["proof_valid"]]
    any_err = [i for i in ids if (not rows[i]["statement_faithful"]) or (not rows[i]["proof_valid"])]
    by_stub = {}
    for flag, label in ((True, "stub_exposed"), (False, "stub_free")):
        sub = [i for i in ids if key_map[i]["stub_exposed"] == flag]
        k_sf = sum(not rows[i]["statement_faithful"] for i in sub)
        k_pv = sum(not rows[i]["proof_valid"] for i in sub)
        k_any = sum((not rows[i]["statement_faithful"]) or (not rows[i]["proof_valid"]) for i in sub)
        by_stub[label] = {
            "n": len(sub),
            "statement_error_k": k_sf,
            "statement_error_rate": round(k_sf / len(sub), 4),
            "proof_error_k": k_pv,
            "proof_error_rate": round(k_pv / len(sub), 4),
            "any_error_k": k_any,
            "any_error_rate": round(k_any / len(sub), 4),
        }
    return {
        "n": n,
        "statement_error_k": len(sf_err),
        "statement_error_rate": round(len(sf_err) / n, 4),
        "statement_error_wilson95": wilson_ci(len(sf_err), n),
        "statement_error_ids": sf_err,
        "proof_error_k": len(pv_err),
        "proof_error_rate": round(len(pv_err) / n, 4),
        "proof_error_wilson95": wilson_ci(len(pv_err), n),
        "proof_error_ids": pv_err,
        "any_error_k": len(any_err),
        "any_error_rate": round(len(any_err) / n, 4),
        "any_error_wilson95": wilson_ci(len(any_err), n),
        "any_error_ids": any_err,
        "by_stub": by_stub,
    }


def main() -> None:
    res_dir = HERE / "results"
    key_list = json.loads((res_dir / "blinded_survivor_key_30.json").read_text(encoding="utf-8"))
    key_map = {str(x["audit_id"]): x for x in key_list}
    ids = sorted(key_map.keys())

    codex_rows = parse_jsonl_from_raw(res_dir / "judge_codex_30.jsonl.raw")
    agy_rows = parse_jsonl_from_raw(res_dir / "judge_agy_30.jsonl.raw")

    assert len(codex_rows) == 30, f"Expected 30 codex rows, got {len(codex_rows)}"
    assert len(agy_rows) == 30, f"Expected 30 agy rows, got {len(agy_rows)}"

    # Save clean parsed JSONLs
    (res_dir / "judge_codex_30.jsonl").write_text(
        "\n".join(json.dumps(codex_rows[i], ensure_ascii=False) for i in ids) + "\n", encoding="utf-8"
    )
    (res_dir / "judge_agy_30.jsonl").write_text(
        "\n".join(json.dumps(agy_rows[i], ensure_ascii=False) for i in ids) + "\n", encoding="utf-8"
    )

    sf_c = [codex_rows[i]["statement_faithful"] for i in ids]
    sf_a = [agy_rows[i]["statement_faithful"] for i in ids]
    pv_c = [codex_rows[i]["proof_valid"] for i in ids]
    pv_a = [agy_rows[i]["proof_valid"] for i in ids]
    any_c = [codex_rows[i]["statement_faithful"] and codex_rows[i]["proof_valid"] for i in ids]
    any_a = [agy_rows[i]["statement_faithful"] and agy_rows[i]["proof_valid"] for i in ids]

    both_flag_any = [i for i in ids if (not any_c[ids.index(i)]) and (not any_a[ids.index(i)])]
    either_flag_any = [i for i in ids if (not any_c[ids.index(i)]) or (not any_a[ids.index(i)])]

    out = {
        "label": "reading (blinded dual-model audit of n=30 Mathlib v4.35.0 round-trip survivors; not Lean-checked; no DT)",
        "codex": summarize_judge(codex_rows, key_map),
        "agy": summarize_judge(agy_rows, key_map),
        "agreement": {
            "n": 30,
            "statement_faithful_agree": round(sum(x == y for x, y in zip(sf_c, sf_a)) / 30, 4),
            "statement_faithful_kappa": cohen_kappa(sf_c, sf_a),
            "proof_valid_agree": round(sum(x == y for x, y in zip(pv_c, pv_a)) / 30, 4),
            "proof_valid_kappa": cohen_kappa(pv_c, pv_a),
            "overall_clean_agree": round(sum(x == y for x, y in zip(any_c, any_a)) / 30, 4),
            "overall_clean_kappa": cohen_kappa(any_c, any_a),
            "both_flag_error_ids": both_flag_any,
            "either_flag_error_ids": either_flag_any,
        },
    }
    (res_dir / "survivor_audit_summary.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
