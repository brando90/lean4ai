# Preregistration: Exp 05, Stage 2 Training-Format vs. Active Content Harm (`mix_2M` vs. `nl_1M`), Syntax-Cleaned Lean (`lean_clean_2M`), and Zero-Format-Confound MMLU + 8M Re-Eval (12-25-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/PREREG.md>

**Date:** 12-25-2026 (frozen before any Exp 05 GPU training or evaluation job launches)

**TLDR:** Exp 04 refuted H1 at 2M tokens under the format-controlled instructed-boxed eval (`lean_2M - nl_2M = -15.4 pp` on MATH-500, `p = 0.00039`, `df = 2`; `lean_2M - base = -6.2 pp`), but left open whether pure-Lean harm comes from *active content poisoning* or *training-time format/task displacement*. Exp 05 executes Exp 04's deferred **Stage 2** (`mix_2M` = 1M Lean + 1M NL vs. dosage-matched `nl_1M` = 1M NL, seeds `42, 43, 44`), adds a deterministic syntax-cleaned Lean arm (`lean_clean_2M`, 2M unique tokens, seeds `42, 43, 44`), evaluates zero-format-confound 0-shot log-probability MMLU Math (`abstract_algebra`, `college_mathematics`, `high_school_mathematics`) across all arms and seeds, and runs an eval-only instructed-boxed + MMLU sweep on Exp 01's already-trained 8M Sherlock adapters. All numbers are **benchmark scores** (no Lean check, no differential testing).

## 1. Primary Confirmatory Question (Exp 04 Stage 2, frozen rule)

Does adding 1M tokens of unfiltered informalized Lean (`AI4M/leandojo-informalized`) on top of 1M tokens of natural-language math (`AI-MO/NuminaMath-CoT`) actively harm, leave inert, or improve natural-language math reasoning when training-time answer format is anchored by the NL half?

- **Model & recipe:** `Qwen/Qwen3-4B-Base`, LoRA (`r=16, alpha=32, dropout=0.05`, all 7 proj modules), `lr=2e-5`, cosine schedule, `warmup_ratio=0.05` (integer `warmup_steps`), `micro_batch=2`, `grad_accum=16`, `max_seq_len=1024`, `bf16`, 1 epoch, response-only loss masking — identical to Exp 01, Exp 03, and Exp 04.
- **Data lineage (nested prefixes, exact token counts):**
  - `nl_1M`: exact `1,000,000`-token prefix of Exp 03/04 `nl_2M` (`AI-MO/NuminaMath-CoT`).
  - `mix_2M`: exact `1,000,000`-token prefix of Exp 03/04 `lean_2M` (`AI4M/leandojo-informalized`) + exact `nl_1M`, shuffled with seed `42` (`2,000,000` tokens total, 50/50 split).
- **Seeds:** `42, 43, 44` for both `nl_1M` and `mix_2M` (6 cells, all run on identical SNAP `mercury2` RTX A4000 16 GB GPUs).
- **Primary eval & grader:** Exp 03 `eval_formatted.py` (instructed-boxed prompt: `"Put your final answer within \boxed{}."`), greedy, `max_new_tokens=1024`, `batch_size=16`, MATH-500 (`n=500`) and GSM8K (`n=1,319`), graded with frozen Exp 04 `grader_v2.py` (v2.1, tuple-aware and percent-aware).
- **Primary decision rule (MATH-500, two-sided paired t-test on `d(s) = acc(mix_2M, s) - acc(nl_1M, s)`, `df = 2`, Bonferroni `p < 0.025`):**
  1. **Active content harm:** `d(s) < 0` on all 3/3 seeds and `p < 0.025`.
  2. **Positive transfer when format is anchored:** `d(s) > 0` on all 3/3 seeds and `p < 0.025`.
  3. **Inert / task-format displacement:** `|mean(d)| <= 0.015` (1.5 pp) and `p >= 0.025`.
  4. **Inconclusive / moderate shift:** otherwise.
  GSM8K is reported beside MATH-500 under the same `p < 0.025` Bonferroni threshold.

## 2. Secondary Experiments (Locked Before Launch)

1. **Syntax-cleaned Lean arm (`lean_clean_2M`, seeds `42, 43, 44`, `mercury2`):** Exact `2,000,000` unique tokens packed from `AI4M/leandojo-informalized` rows passing deterministic cleaning: no code fences (```` ``` ````), no Lean 3 `begin` blocks, `len(response) >= 100` chars, and `< 10.0` Lean syntax markers per 1,000 chars (`14,675` rows / `4.32M` tokens available -> zero repetition). Tests whether removing syntax leaks and short stubs recovers the `-15.4 pp` MATH-500 deficit vs. `nl_2M` or the `-6.2 pp` drop below `base`.
2. **Zero-format-confound conceptual/college math breadth (`eval_mmlu.py`, 0-shot option log-probability):** `cais/mmlu` subsets `abstract_algebra` (`n=100`), `college_mathematics` (`n=100`), and `high_school_mathematics` (`n=270`; pooled `n=470`), evaluated by comparing log-probabilities of options `" A"`, `" B"`, `" C"`, `" D"` immediately after `"Answer:"` (zero `\boxed{}` extraction confound). Run on `base` plus all 3 seeds (`42, 43, 44`) of `lean_2M`, `nl_2M`, `nl_1M`, `mix_2M`, and `lean_clean_2M`.
3. **Exp 01 8M Sherlock audits & eval-only instructed/MMLU sweep (`sherlock/`):**
   - SHA-256 verification of Sherlock Exp 01 `data_manifest.json` against Exp 03 rebuilt arms (already verified byte-identical on CPU).
   - Grader v2.1 regrade of all 14 saved Exp 01 8M prediction files (already verified on CPU).
   - Eval-only Slurm array (`--array=0-6`, zero training) running instructed-boxed MATH-500/GSM8K + 0-shot MMLU Math on `base` and all 6 already-trained Exp 01 8M adapters (`lean_unfiltered` and `nl_math_control`, seeds `42, 43, 44`).

## 3. Not Claimed

This experiment still uses unfiltered or syntactically cleaned `AI4M/leandojo-informalized` (not a scaled Lean-checked round-trip filtered corpus, which remains Wave 2). All scores are **benchmark scores** (no Lean check, no DT).
