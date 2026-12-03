"""Split results/judge_sample_*.jsonl into 25-item judge batches (run from the experiment folder)."""

import json
import pathlib

out = pathlib.Path("judge/batches")
out.mkdir(parents=True, exist_ok=True)
for arm in ("lean_unfiltered", "nl_math_control"):
    items = [json.loads(line) for line in open(f"results/judge_sample_{arm}.jsonl", encoding="utf-8")]
    for b in range(0, len(items), 25):
        batch = []
        for it in items[b:b + 25]:
            x = {"id": it["id"], "problem": it["problem"][:1500], "solution": it["solution"][:3000]}
            if "lean_traced_tactics" in it:
                x["lean_traced_tactics"] = it["lean_traced_tactics"][:1500]
            batch.append(x)
        (out / f"{arm}_{b // 25:02d}.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in batch) + "\n")
