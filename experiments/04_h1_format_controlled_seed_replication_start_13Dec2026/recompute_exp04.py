"""Independent recompute of Exp 04 from raw predictions (own loaders, own stats; only the frozen grader_v2.1 is reused for v2 correctness).
Benchmark score only. Run from the exp04 folder."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grader_v2 as g2
em = g2.em
E3 = HERE.parent / "03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/results/followup"
def d(cell, s):
    if cell == "base": return E3/"base/seed_42/eval_boxed_instruction"
    return (E3/cell/"seed_42" if s == 42 else HERE/"results/runs"/cell/f"seed_{s}")/"eval_boxed_instruction"
def corr(path, bench):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    return {str(r["id"]): int(bool(g2.grade_row_v2(r, bench))) for r in rows}
def t2p(t):  # two-sided p, df=2, by numeric integration of the t density
    f = lambda x: (1 + x*x/2) ** -1.5 / (2*math.sqrt(2))
    n = 200000; a = abs(t); h = a/n
    area = sum(f((i+.5)*h) for i in range(n)) * h
    return 1 - 2*area
def mean(x): return sum(x)/len(x)
out = {}
for b, bench, fn, N in (("math500","MATH-500","preds_math500.jsonl",500),("gsm8k","GSM8K","preds_gsm8k.jsonl",1319)):
    base = corr(d("base",None)/fn, bench)
    acc = {}
    for c in ("lean_2M","nl_2M"):
        for s in (42,43,44):
            r = corr(d(c,s)/fn, bench); assert len(r)==N
            acc[(c,s)] = mean(list(r.values()))
    dl = [acc[("lean_2M",s)]-acc[("nl_2M",s)] for s in (42,43,44)]
    m = mean(dl); sd = math.sqrt(sum((x-m)**2 for x in dl)/2); t = m/(sd/math.sqrt(3))
    h = 4.302652729911275*sd/math.sqrt(3)
    out[b] = {"base": mean(list(base.values())), "lean": [acc[("lean_2M",s)] for s in (42,43,44)], "nl": [acc[("nl_2M",s)] for s in (42,43,44)],
              "deltas": dl, "mean": m, "sd": sd, "t": t, "p": t2p(t), "ci95_mean_delta": [m-h, m+h]}
print(json.dumps(out, indent=1))
