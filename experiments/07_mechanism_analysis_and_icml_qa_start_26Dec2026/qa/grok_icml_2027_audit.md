**Verdict:** this is a careful negative result on one weak recipe. It is **Not Ready** for the International Conference on Machine Learning (ICML) 2027. Realistic tier today: **Reject**. After Experiment 05 finishes cleanly: still **Not Ready**, **Reject to Borderline Reject**. Award paper: **no**.

The live cluster state also contradicts the launch premise. As of 12-26-2026 00:23 CST, Experiment 05 (`~/lean4ai/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/`) is in instructed-boxed evaluation on Stanford Network Analysis Project (SNAP) `mercury2`: all 9 cells are running `eval_exp05_boxed.py`. SNAP `skampere1` has **0 idle** 80GB A100s. GPUs 0–5 and 7 are at 96–100% utilization; GPU 6 holds 5,165 / 81,920 MiB at 1% utilization. Sherlock job `57101169` for Experiment 05b was not reachable from this Mac (`Host key verification failed`).

Paper under audit: *Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter* (`~/lean4ai/latex_paper/lean2agi_tmlr_2026/`). Last manuscript edit: 11-29-2026. None of Experiments 01, 03, 04, 05, or 06 are in that draft. ICML 2027 deadlines: abstract 01-14-2027, full paper 01-22-2027.

---

## 1. Honest current state

**What is actually established.** Hypothesis 1 (H1) said supervised fine-tuning (SFT) on informalized Lean proofs would beat a token-matched natural-language (NL) math SFT control on MATH-500 and GSM8K. On the public 2026 runs, that claim is false for unfiltered `AI4M/leandojo-informalized` Low-Rank Adaptation (LoRA) SFT of `Qwen/Qwen3-4B-Base`.

The decisive completed test is Experiment 04 (`~/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/`, commit `8849d91`). All numbers below are **benchmark scores** from `~/lean4ai/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/exp04_summary.json`, instructed-boxed eval, grader v2.1, MATH-500 `n=500`, GSM8K `n=1,319`.

| Arm | MATH-500 benchmark score | GSM8K benchmark score |
|---|---|---|
| Base, no SFT | 0.548 [0.504, 0.591] Wilson 95% | 0.7528 [0.729, 0.775] |
| Lean 2M, seeds 42/43/44 | 0.488, 0.484, 0.486 (mean 0.486) | 0.8522, 0.8597, 0.8590 (mean 0.857) |
| NL 2M, seeds 42/43/44 | 0.636, 0.642, 0.642 (mean 0.640) | 0.8726, 0.8863, 0.8704 (mean 0.876) |

Lean minus NL on MATH-500 is **-0.154** [-0.167, -0.141], paired t-test `p=0.00039`, df=2, null of zero difference, threshold `p<0.025` from the frozen Experiment 04 preregistration. Lean minus base on MATH-500 is **-0.062**, `p=0.00035`: the Lean arm is below the untuned model. Even if every unanswered Lean MATH-500 item were scored correct, the upper bounds 0.610 / 0.618 / 0.620 still trail NL by 2.6 / 2.4 / 2.2 percentage points. On GSM8K, Lean minus NL is -0.0195, `p=0.0476`, which misses the 0.025 gate; Lean is still +0.104 above base. Do not write “GSM8K collapsed.”

Experiment 01 (`~/lean4ai/experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`) already failed the 8M-token gate under the uninstructed prompt: MATH-500 Lean minus NL **-0.362**, `p=0.000275`. Experiment 03 (`~/lean4ai/experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/`) showed why a large part of that gap is format and task mismatch: 0.65% of Lean targets have an explicit answer marker versus 93.5% of NL targets; adding `\boxed{}` at eval recovered about 55% of the 2M MATH-500 gap and still left Lean behind.

**What is scientifically real, and still small.** The strongest methods result is the compile-versus-faithful diagnostic in `brando90/agi4lean` `experiments/03_passk_small_models/`: the same Lean check accepts 94.5% of ProofNet gold statements taken from a different task, and 99.1% on MiniF2F. Exact match is at most 0.3% at pass@1. The Qwen3 ProofNet-v3 compile numbers in `~/lean4ai/experiments/qwen3_repro_2026_11_01/results/` are real Lean-checked compile rates (183 tasks, N=100): pass@100 0.967 / 0.989 / 0.995 for 1.7B / 4B / 8B. They measure “Lean accepts a statement,” which this project itself showed is a weak fidelity metric.

The Mathlib v4.35.0 round trip in `~/lean4ai/experiments/lean_to_nl_modern_pilot_2026/` keeps 167/200 statements (83.5%, Wilson 95% CI [77.7%, 88.0%], Lean-checked). Experiment 06 (`~/lean4ai/experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/`) is the right follow-up: `def ... :=` stubs do not explain survival (86.0% vs 81.3%, Fisher `p=0.446`), and a blinded dual-model reading audit of 30 survivors finds 4/30 consensus errors (13.3%, Wilson [5.3%, 29.7%]) and 7/30 union errors, all 4 consensus errors in stub-exposed items. That audit is model reading, `n=30`, Cohen’s kappa 0.67, with statement-faithfulness kappa 0.0 because one judge flagged 0 statement errors. It is not a human mathematician audit, and **zero** of those 167 pairs have been used for SFT.

**What is still missing.** One base model. LoRA only. One stale informalized corpus. No Wave 2 Lean-checked filtered training arm. The NL control is competition chain-of-thought (`AI-MO/NuminaMath-CoT`); the Lean arm is library proof prose. Token matching does not make those the same task. Experiment 03 judges flagged 66% of sampled Lean rows for a clear error or hallucination, with the caveat that Lean rows were judged against tactics and NL rows were not.

**If Experiment 05 finishes cleanly.** You get a mechanism split (`mix_2M` vs `nl_1M`), a syntax-cleaned Lean arm, and zero-format Massive Multitask Language Understanding (MMLU) Math log-probabilities. That can tell you whether pure-Lean harm is content poisoning or format/task displacement. It still leaves H1 untested on filtered modern Lean, on a second model family, and under full fine-tuning.

---

## 2. ICML 2027 readiness (results only)

ICML reviewers score soundness, significance, and originality. Soundness of the **narrow** negative result is decent: preregistration, 3 seeds, independent recompute, format bound. Significance and originality of the **paper-level** claim are weak. A negative result on a corpus the authors already diagnosed as off-task and often unfaithful does not settle whether informalized Lean can help NL math.

| Date | Ready? | Realistic ICML tier |
|---|---|---|
| Today, pre-Experiment 05 scores | **Not Ready** | **Reject** |
| After Experiment 05 finishes cleanly | **Not Ready** | **Reject**, or **Borderline Reject** only if the paper is scoped as a controlled negative result on unfiltered LeanDojo informalizations |

Solid Accept would require, at minimum, a second model family, a filtered or modern informalized Lean arm at a real token budget, and a claim that matches those tests. Spotlight, Oral, and Award are not in range.

Transactions on Machine Learning Research (TMLR) is the honest venue for this record. ICML wants a result that changes what the community should believe. Today the community can already believe “bad informalizations plus format mismatch hurt MATH-500 on one 4B LoRA run.”

---

## 3. Award paper assessment

This cannot become an ICML 2027 Outstanding or Award paper on the current trajectory.

Award papers change a field-level belief with evidence that would have been persuasive if the sign had flipped. Here the positive H1 result was never given a fair test: the filtered modern corpus does not exist at SFT scale, the only trained Lean corpus is the one Experiment 03 already diagnosed as mismatched, and every downstream number is one Qwen3-4B LoRA recipe.

Award-level would require one of these, with multi-family replication and held-out math benchmarks:

1. A Lean-checked, human-audited informalization pipeline whose SFT **beats** a task-matched NL control, or
2. A general demonstration that the standard informalize-and-compile recipe systematically fails, plus a filter that **changes downstream benchmark scores**, not only survival rates.

Neither exists. Experiment 06’s 13.3% residual error rate also blocks any claim that the current round-trip filter is an award-level fidelity oracle.

---

## 4. Highest-leverage next experiments

Ranked for ICML, then for what can actually run on a GPU.

**Scientific rank**

1. **[p 8/10] (c) High-quality / modern informalized Lean corpus.** This is the untested H1. Wave 2 is still blocked: 167 survivors cannot fill a 2M-token arm. Build filtered Mathlib v4.35.0 pairs first; then train `lean_filtered_2M` vs `nl_2M` vs base, 3 seeds, same instructed-boxed eval.
2. **[p 8/10] (a) Second model family.** Required before any ICML claim that survives Reviewer 2. Use **`Meta-Llama-3.1-8B`**, the cached non-Qwen base. Keep Qwen3-1.7B off this slot: same family. Keep `deepseek-math-7b-base` as a later math-specialized check, because the public Lean corpus was informalized with DeepSeekMath.
3. **[p 7/10] (d) Mechanism / forgetting analysis on existing Experiment 03–05 predictions.** Cheap, mostly CPU, and already half-done by Experiments 02 and 03. Finish item-level error types, boxed-share, and MATH-500 category drops on saved predictions while Experiment 05 evals finish.
4. **[p 6/10] (b) Full fine-tuning vs LoRA.** Necessary ablation, second to family and data. Run it on `Qwen/Qwen3-4B-Base` after the Llama replication, same 2M arms.

**#1 GPU experiment to launch tonight:** the Llama-3.1-8B Experiment 04 replication. **Do not launch it on skampere1 right now.** There is no free 80GB A100.

When a card is actually free, run this exact job:

- Model: `Meta-Llama-3.1-8B` base
- Arms: eval-only base; `lean_2M`; `nl_2M`
- Data: the same Experiment 03/04 2M-token files
- Recipe: LoRA `r=16`, `alpha=32`, `lr=2e-5`, 3 seeds `42, 43, 44`, same token budget and instructed-boxed MATH-500 + GSM8K eval, grader v2.1
- Budget: 1 base eval + 6 train/eval cells
- Decision rule: same as Experiment 04. H1 stays dead on this corpus if Lean trails NL on MATH-500 in all 3 seeds. A sign flip would reopen H1 and force the Wave 2 filtered-corpus run.

Until skampere1 has a confirmed empty GPU, the useful work tonight is Experiment 05 harvest plus the CPU mechanism analysis. Disk on this Mac is also a blocker for the shared-state log: 106 MiB free, so the audit log line is local and unpushed.

**Checks not performed:** human audit of round-trip survivors; live Sherlock status of Experiment 05b; independent regrade of Experiment 04 raw predictions; Hugging Face cache listing on skampere1.

**TLDR-end:** [lean4ai: ICML 2027 SAC audit] H1 is refuted for unfiltered Lean LoRA SFT on Qwen3-4B; ICML 2027 is Not Ready / Reject, Award is out of range, and the planned skampere1 launch cannot start because no 80GB A100 is idle.
