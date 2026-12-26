"""Independent check of Exp 09: recompute cell counts from raw predictions with the frozen
grader v2.1 and compare against Exp 05's committed summary and Exp 09's own summary.
Benchmark score; no Lean check; no DT."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_mix_step_context as a

HERE = Path(__file__).resolve().parent
ours = json.loads((HERE / "results/mix_step_context_summary.json").read_text())
exp05 = json.loads((a.E05.parent / "exp05_summary.json").read_text())["cells"]
mism = []
checked = 0
for key, ref in exp05.items():
    parts = key.split("/")
    if parts[-1] not in ("math500", "gsm8k"):
        continue
    bench = "MATH-500" if parts[-1] == "math500" else "GSM8K"
    arm = parts[0]
    seed = 42 if arm == "base" else int(parts[1].split("_")[1])
    if arm not in ("base", "nl_1M", "nl_2M", "mix_2M", "lean_2M", "lean_clean_2M"):
        continue
    rows = a.load(arm, seed, bench)
    c = sum(v["correct"] for v in rows.values())
    checked += 1
    if c != ref["correct"]:
        mism.append((key, c, ref["correct"]))
    if ours["cells"][f"{bench}/{arm}/{seed}"]["correct"] != c:
        mism.append(("ours", key))
# primary contrast recomputed from counts
d = []
for s in a.SEEDS:
    m = sum(v["correct"] for v in a.load("mix_2M", s, "MATH-500").values())
    n = sum(v["correct"] for v in a.load("nl_1M", s, "MATH-500").values())
    d.append((m - n) / 500)
mean, sd, t, p = a.t_p_df2(d)
out = {"cells_checked_against_exp05": checked, "mismatches": mism,
       "mix_minus_nl_1M_math500": {"deltas": d, "mean": mean, "p": p},
       "label": "benchmark score"}
(HERE / "results/independent_recompute_exp09.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
