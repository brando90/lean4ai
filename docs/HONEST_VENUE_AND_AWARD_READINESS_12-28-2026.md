# Honest Venue & Award Readiness Assessment — `brando90/lean4ai` (12-28-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/docs/HONEST_VENUE_AND_AWARD_READINESS_12-28-2026.md>

**Manuscript:** *"Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter"* ([`00_main_tmlr_2026.pdf`](../latex_paper/lean2agi_tmlr_2026/00_main_tmlr_2026.pdf), double-blind, `26/26` `verify_paper_numbers.py` checks, `0` warnings/overfull/leaks; Stanford Library / arXiv versions [`main.pdf`](../latex_paper/lean2agi_tmlr_2026/main.pdf) and [`00_main_arxiv.pdf`](../latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf)).

**Direct Answer to Brando's Honesty Prompt:**
> *"Honestly, what is the state of this project? Do you think it's ready to be submitted (given the results, knowing the manuscript might need more work) to ICML 2027 (or its true target venue)? Or to be an award paper? Be as honest as possible."*

---

## 1. Executive Verdict Table (As of 12-28-2026, Reconciled with Independent Opposite-Family QA)

| Venue / Bar | Current State (Exp 01–13 Complete; Post-QA Wording Fixes) | Recommendation |
|:--|:--|:--|
| **TMLR (True Target Venue)** | **Submit-ready: ~75–85% Accept** (`clauded-vals` Opus 5.5 independent estimate: `75–80%` post-fixes) | **SUBMIT TO TMLR** (and Stanford Digital Repository technical report) |
| **ICML 2027 Main Track** | **4.0–5.0 / 10 (Weak Reject / Borderline, ~10–25% Accept**; `clauded-vals`: `4/10`, `10–20%`) | **HOLD / DO NOT FORCE FOR ICML 2027** unless scaled 2M–8M filtered SFT + human audit + proof benchmark land |
| **ICML Best Paper / Award** | **`< 1%` (No)** | **Not in contention** |

---

## 2. What Is Genuinely Strong Today

1. **Well-controlled negative-transfer core across two model families (3 seeds each, preregistered):**
   - On `Qwen/Qwen3-4B-Base`, unfiltered public informalized Lean (`AI4M/leandojo-informalized`) loses to token-matched natural-language math (`AI-MO/NuminaMath-CoT`) on MATH-500 (`n=500`) across every control: 8M original prompt (`-36.20 pp`, `p = 0.00027`), 2M format-controlled (`-15.40 pp`, `p = 0.00039`, format upper bound holds `3/3` seeds), 8M format-controlled (`-15.73 pp`, `p = 0.0014`, format UB `3/3` seeds), 124-step matched (`-16.00 pp`, `p = 0.00021`), syntax-cleaned (`-16.13 pp`, `p = 0.0102`), $4\times$ lower learning rate `5e-6` (`-13.60 pp`, `p = 0.0099`), and 63-step-matched mixture (`-10.20 pp`, `p = 0.00013`).
   - On a second model family (`NousResearch/Meta-Llama-3.1-8B`, **Exp 11 complete `7/7` cells**, step-matched `129` updates, 3 seeds), Lean again loses significantly on MATH-500 (`-16.40 pp`, `p = 0.00064`, though confounded by `86.0%` no-answer) and **substantively on GSM8K (`-15.34 pp`, `p = 0.00236`, `0.15%` no-answer, format UB holds `3/3` seeds)** while gaining `+15.74 pp` above base (inferior positive transfer) and remaining neutral on 0-shot MMLU Math (`+1.42 pp`, `p = 0.104`).
2. **Lean-checked methodological contribution:**
   - Mismatched ProofNet gold statements compile `94.5%` of the time (`99.1%` MiniF2F), proving compile `pass@k` (`0.967–0.995` for Qwen3-Base) is not semantic fidelity.
   - Our Mathlib `v4.35.0` round-trip fidelity filter retains `167/200` (`83.5%`, 95% Wilson CI `[77.7%, 88.0%]`) with a rigorous dual-model blinded audit (Exp 06: `4/30 = 13.3%` consensus errors, all stub-exposed, honestly revealing limits like `p167`).
3. **High scientific honesty, scoped causal follow-ups (Exp 13), & zero-leak hygiene:**
   - Every claim carries explicit evidence labels (`Lean-checked`, `benchmark score`, `reading`, `no DT`), independent recompute scripts pass with `0` mismatches, double-blind `00_main_tmlr_2026.pdf` passes `26/26` automated checks (`0` leaks across body + appendix, `0` LaTeX warnings/overfull boxes), and **Exp 13 (`9/9` cells)** directly addressed both confounds flagged in prior QA: (a) holding all `167/167` round-trip-filtered statements (paired with unchecked informal proofs) and exact `30,215` response tokens fixed (`~11.5` epochs) showed Exp 12's `+10.27 pp` NL-prompt gain did not survive (`-2.13 pp`, `p = 0.396`, `-10.33 pp` below base, `p = 0.00216`); (b) `nl_373k_1epoch` (`63.33%`, `770` rows, `25` steps) showed adding `~373k` Lean tokens and `1,246` Lean rows (`38` extra updates, no neutral-filler control) lowered MATH-500 by `-5.27 pp` (paired `p = 0.0234`, Welch `p = 0.0200`) alongside `-4.94 pp` from NL-dosage reduction.

---

## 3. Why This Is a TMLR Paper, NOT an ICML 2027 Main-Track or Award Paper

Even after complete 3-seed Exp 11 (`7/7`) and Exp 13 (`9/9`), **six structural gaps cap ICML 2027 at Weak Reject / Borderline (`4.0–5.0/10`) and keep Best Paper/Award at `< 1%`:**

0. **In-domain proximity of the NL control corpus (`AI-MO/NuminaMath-CoT`):** `NuminaMath-CoT` contains competition-style MATH/GSM8K problems much closer to the test distribution than Mathlib theorems, so Lean trailing NL is partly expected; Lean-vs-base (`-6.20 pp` Exp 04, `-5.53 pp` Exp 05b, `-10.33 pp` Exp 13A on MATH-500; `+10.4` to `+15.7 pp` above base on GSM8K) carries the primary test of absolute degradation vs. gain.
1. **Filtered-data SFT is still mini-scale (`30.2k` response / `71.9k` total unique tokens, `167` filtered statements with unchecked proofs):** A top ICML reviewer will ask: *"You built a round-trip filter, showed unfiltered 2023 LeanDojo hurts at 2M–8M tokens, and only trained on 167 filtered modern pairs. What happens at 2M–8M unique filtered tokens?"*
2. **Zero human mathematician validation of the round-trip filter:** Exp 06 used two LLM judges (`kappa = 0.67` overall, `kappa = 0.0` degenerate on statements). Without a 30–50 item human mathematician audit, the filter remains an automated proxy.
3. **LoRA-only (`r = 16`) fine-tuning with no full-parameter SFT or RL/GRPO:** Reviewers will reasonably ask whether full fine-tuning, continued pretraining, or reinforcement learning (e.g., GRPO) on informalized proofs behaves differently from rank-16 LoRA SFT.
4. **Benchmark scope omits proof-writing / Olympiad / Putnam tasks:** Evaluating primarily on short-answer computational math (MATH-500, GSM8K) and 0-shot MMLU Math tests transfer to computational problem-solving, not natural-language theorem proving where Mathlib proofs might actually help.
5. **Withheld 2024 AWS tables & TMLR formatting:** Roughly 1.5 pages still document withheld 2024 industry runs awaiting written collaborator sign-off (Soonho Kong, Zhizhen Qin), and the manuscript is a 16-page TMLR-formatted empirical report rather than an 8-page ICML submission.

**Why TMLR is the ideal true target venue:** TMLR's official acceptance criterion is *"claims are well-supported by evidence and of interest to at least a portion of the community"* — explicitly welcoming careful negative results, mechanistic confounds, and reproducibility audits without requiring hype or frontier-scale retraining. With Exp 11 complete (`7/7`), Exp 13 complete (`9/9`), and all QA scoping fixes applied, this manuscript is a **~75–85% TMLR accept** (`clauded-vals` Opus 5.5 independent estimate: `75–80%`).

---

## 4. Round-Trip Filter Scaling Evaluation (Agenda Item 3)

We evaluated scaling the Mathlib `v4.35.0` round-trip fidelity filter (`experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/`) from `200` theorems (`167` survivors = `30,215` response / `71,941` total tokens under `Qwen3-4B-Base`) toward a larger unique-token training corpus under the `$0.00` paid-API constraint:

- **Measured per-pair cost from the 200-theorem pilot:**
  - `200` pairs (`167` kept, `83.5%` survival) used `~0.9M` writer tokens (file-context informalization) + `~0.67M` initial draft tokens (skipped in a single-pass file-context pipeline) + `9` batched Codex re-formalization calls + `~200` Lean `v4.35.0` equivalence checks (`Rt.lean`).
  - **Tokens per kept pair:** `~431` total tokens (`~181` response tokens) under `Qwen3-4B-Base`.
  - **Target scale for a 1M–2M total-token filtered corpus:** `2,320` kept pairs (`~2,780` attempted, `1M` total tokens) to `4,640` kept pairs (`~5,560` attempted, `2M` total tokens), requiring `~12.5M–25M` LLM writer tokens + `~125–250` batched re-formalization calls + `~2,800–5,600` Lean `v4.35.0` checks.
- **Decision & recommendation (`$0.00` spend, updated post-Exp 13):**
  - **Exp 13 strongly validates NOT spending multi-day compute scaling the round-trip filter blindly right now:** Holding all `167/167` filtered modern Mathlib `v4.35.0` statements (paired with unchecked informal proofs) and exact `30,215` supervised response tokens fixed with full NL theorem prompts still dropped MATH-500 by **`-10.33 pp` below base (`44.47%` vs `54.80%`, `p = 0.00216`)** and **`-22.73 pp` below the exploratory unmatched Exp 12 computational NL reference (`paired p = 0.00145`, `Welch p = 0.00018`)**. Scaling to `2M` tokens (`~4,640` kept pairs, ~1–2 days via local open-weight vLLM on SNAP) is only warranted if targeting ICML 2027 (where reviewers demand a `2M`-token filtered arm alongside a human mathematician audit and Olympiad/proof-writing evaluation).
  - For **TMLR submission**, the current `167`-survivor pilot + complete `3`-seed Exp 11 (`7/7`) + Exp 13 (`9/9`) is already complete and well-supported (`~75–85%` accept odds).
