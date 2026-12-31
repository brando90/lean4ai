# Mathlib filtering feasibility check (12-31-2026)

**As of 12-31-2026.** The checker tests whether one Mathlib pool supports a fair comparison of statement filtering and random selection in supervised fine-tuning. See the [frozen plan](PREREG.md) and [results and remaining gate](results.md). Python 3.10 or later is sufficient for the checker.

## Inputs

Prepare these files from the authorized source snapshot. Keep the proposal, source rows and public test prompts in their existing approved locations. The checker reads local files and outputs identifiers and counts.

- **Pool JSON Lines** with one source row per line. Use the pilot field names `id`, `mathlib_decl`, `lean_statement`, `theorem_in_words_v2`, `faithful_informal_proof` and `roundtrip_lean_status`. Add integer `prompt_tokens` and `response_tokens` measured **before** the end-of-sequence token and boolean `truncated`. Count with the Experiment 16 tokenizer revision. Encode `"Problem:\n" + statement.strip() + "\n\nSolution:\n"` and `proof.strip() + "\n"` separately with `add_special_tokens=False`, without truncation. The checker adds one supervised end token and applies the context ceiling. Export status `tier1`, `tier2`, `fail`, `timeout`, `x_not_compiled` or `unchecked`. A missing status is treated as unchecked. Rows with missing counts, unknown truncation state or incomplete text are excluded and counted.
- **Held-out JSON Lines** for the public MATH-500 test split (500 prompts) and GSM8K main test split (1,319 prompts). Each row has only an `id` and a `prompt`. Map the public question text to `prompt` with no wrapper. Verify the export against the frozen task snapshots before supplying its digest. The checker screens both the Mathlib statement and informal proof using lowercase ASCII letters and digits as words. The exact and 13-word screens determine exclusions. The eight-word screen reports sensitivity. The output counts pool rows and distinct held-out items hit. One row can contribute to several exclusion reasons.
- **Pilot JSON Lines** from the public pinned snapshot in the command below. The checker uses the complete 200-declaration pilot file solely to exclude declarations and checks its frozen SHA-256 digest.
- **Manifest JSON** gives provenance and SHA-256 digests of the exact exported bytes. See the schema and replace the example strings with identifiers or digests for the supplied files. A digest binds bytes to the report. Verify the upstream source, filter, tokenizer and held-out receipts separately.

```json
{
  "schema": 1,
  "lean": "v4.35.0",
  "mathlib": "v4.35.0",
  "model": "Qwen/Qwen3-4B-Base",
  "revision": "906bfd4b4dc7f14ee4320094d8b41684abff8539",
  "count_recipe": "exp16_separate_prompt_response_before_eos",
  "source_snapshot": "<authorized Mathlib corpus identifier>",
  "roundtrip_receipt": "<frozen statement round-trip record>",
  "token_count_receipt": "<pinned tokenization and trainer accounting record>",
  "heldout_receipt": "<frozen public question export record>",
  "pool_sha256": "<SHA-256 of mathlib_pool.jsonl>",
  "math500_sha256": "<SHA-256 of math500_prompts.jsonl>",
  "gsm8k_sha256": "<SHA-256 of gsm8k_prompts.jsonl>"
}
```

## Commands

Run tests from the repository root.

```bash
python3 -B -m unittest discover -s experiments/18_mathlib_filter_token_feasibility_start_31Dec2026 -p 'test_*.py' -v
```

With the authorized exports named as above and `pool_manifest.json` available, run from the repository root using Bash or Zsh.

```bash
python3 -B experiments/18_mathlib_filter_token_feasibility_start_31Dec2026/check_feasibility.py \
  --manifest pool_manifest.json --pool mathlib_pool.jsonl \
  --pilot <(git show cc229773d03496f398dc0d6740290284eec59f8c:experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2.jsonl) \
  --math500 math500_prompts.jsonl --gsm8k gsm8k_prompts.jsonl > wave5_feasibility.json
```

Exit 0 reports an exact pair of 2,000,000-token arms per seed. Exit 1 reports a shortfall and leaves the per-seed batch plans empty. Exit 2 reports an input error on standard error. Report files contain source digests, inventories, duplicate group and row counts, held-out overlap counts, and the largest attainable matched total at or below the target. The raw eligible filtered and random counts are upper bounds before reserving disjoint arms. The matched capacity also accounts for both arms competing for each length stratum. Integer token lengths can cause an exact-budget shortfall even when that capacity exceeds two million.

The solver groups available rows by exact full and supervised lengths and solves a bounded integer sum by total length. It breaks allocation ties deterministically using ascending lengths and then ascending supervised sizes within each chosen length. Stable identifier ordering and the three frozen seeds determine sampling. Equal-position rows have the same total and supervised lengths, so both arms have equal row counts, token counts and update sizes, including the last partial update. Source rows are unique within a seed across both arms. Each seed draws anew from the common pool. Record the Python version with the results.

Deduplication counts repeated identifiers and normalized text in separate fields. Lean statements collapse whitespace. Natural-language statements and proofs also normalize Unicode and case. Lexical screening misses semantic paraphrases and differently phrased statements. The pool and overlap checks do not establish whether the filter improves math reasoning.
