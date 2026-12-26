# Experiment 07 Results: Mechanism & Forgetting Analysis + ICML 2027 Readiness Consensus (12-26-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/results.md>

**TLDR:** Unfiltered Lean SFT (`lean_2M`) degrades `Qwen3-4B-Base` across **all 7/7 MATH-500 subjects** relative to `nl_2M`, with the steepest drops below base in `intermediate_algebra` (**−15.5 pp**) and `counting_and_probability` (**−14.9 pp**). It compresses reasoning length by **−13.6%** (`907 -> 784` chars) without leaking Lean tactics, and forgets **73.3** base-correct problems/seed (**46/274** unanimously across all 3 seeds, **30** of which still emit an extractable wrong answer). Audit of `train_metrics.json` also reveals a **+70.2% optimizer-update confound** (`211` updates for `lean_2M` vs. `124` for `nl_2M` at equal 2M tokens). Both round-robin reviewers (`personal-codex` and `cursor-ultra` `grok-4.7-high`) rate the project **Not Ready for ICML 2027** (**Reject to Borderline Reject** today; **Borderline Reject to Borderline Accept** after Exp 05) and **No** for an Award Paper.

All accuracy metrics below are **benchmark scores** (MATH-500 instructed-boxed eval, grader v2.1; no Lean check, no differential testing).

---

## 1. Per-Subject MATH-500 Benchmark Score (3-Seed Mean)

| Subject | N | Base | Lean 2M (3s) | NL 2M (3s) | Lean − Base | Lean − NL |
|---|---:|---:|---:|---:|---:|---:|
| `algebra` | 124 | 0.734 | 0.688 | 0.825 | −0.046 | −0.137 |
| `counting_and_probability` | 38 | 0.526 | 0.377 | 0.553 | −0.149 | −0.175 |
| `geometry` | 41 | 0.366 | 0.431 | 0.512 | +0.065 | −0.081 |
| `intermediate_algebra` | 97 | 0.412 | 0.258 | 0.440 | −0.155 | −0.182 |
| `number_theory` | 62 | 0.613 | 0.522 | 0.753 | −0.091 | −0.231 |
| `prealgebra` | 82 | 0.634 | 0.659 | 0.748 | +0.024 | −0.089 |
| `precalculus` | 56 | 0.321 | 0.256 | 0.446 | −0.065 | −0.190 |
| **Overall** | **500** | **0.548** | **0.486** | **0.640** | **−0.062** | **−0.154** |

- `lean_2M` underperforms `nl_2M` on **7/7 subjects** and drops sharply below untuned `base` on multi-step computational subjects (`intermediate_algebra`, `counting_and_probability`, `number_theory`).

## 2. Item-Level Forgetting vs. New-Solve Transitions (vs. Base = 274/500)

| Arm | Mean Forget / Seed | Forget w/ Extractable Answer | Mean Gain / Seed | Mean Net | Unanimous 3/3 Forget (w/ Answer) | Unanimous 3/3 Gain |
|---|---:|---:|---:|---:|---:|---:|
| `lean_2M` | 73.33 | 55.33 (75.5%) | 42.33 | −31.00 | **46** (**30**) | 27 |
| `nl_2M` | 37.67 | 34.00 (90.3%) | 83.67 | +46.00 | 21 (17) | 60 |

- **75.5%** of Lean-induced forgetting (and **30/46** unanimous 3-seed forgets) still produce an extractable boxed answer that is mathematically wrong—confirming behavioral degradation beyond missing-answer formatting failures.

## 3. Reasoning-Length Compression & Failure Modes

| Cell | Benchmark Score | No Answer | Wrong w/ Answer | Mean Chars | Median Chars | Lean Tactic Leak |
|---|---:|---:|---:|---:|---:|---:|
| `base` | 0.548 | 56 (11.2%) | 170 (34.0%) | 907.2 | 752.0 | 0–few (see JSON) |
| `lean_2M` (42/43/44) | 0.488 / 0.484 / 0.486 | 61 / 67 / 67 (12.2–13.4%) | 195 / 191 / 190 (38.0–39.0%) | 782–789 | 632–642 | no spike |
| `nl_2M` (42/43/44) | 0.636 / 0.642 / 0.642 | 23 / 33 / 23 (4.6–6.6%) | 159 / 146 / 156 (29.2–31.8%) | 933–957 | 780–806 | no spike |

- `lean_2M` compresses generated reasoning chains by **~13.6%** relative to `base` (`907 -> 784` chars) and **~17.2%** relative to `nl_2M` (`947 -> 784` chars), consistent with shorter theorem-proving prose displacing multi-step computational derivations.

## 4. Optimizer-Update Confound Audit (Exp 04 `train_metrics.json`)

| Arm | Train Tokens | Train Rows | Optimizer Updates (`global_step`) | Final Train Loss |
|---|---:|---:|---:|---:|
| `lean_2M` (seeds 43, 44) | 2,000,000 | 6,750 | **211** | 0.5916 / 0.5913 |
| `nl_2M` (seeds 43, 44) | 2,000,000 | 3,962 | **124** | 0.4318 / 0.4310 |

- At equal 2M total tokens, `lean_2M` received **+70.2% more gradient updates** (`211` vs. `124`) because Lean examples are shorter. Controlling for optimizer updates (`max_steps=124`) is now preregistered as Exp 08a.

---

## 5. Two-Lane Round-Robin ICML 2027 & Award-Paper QA Consensus

Run on non-Anthropic round-robin lanes per standing policy:
- **Lane 1 (`personal-codex`):** [`qa/codex_icml_2027_audit.md`](qa/codex_icml_2027_audit.md)
- **Lane 2 (`cursor-ultra` / `grok-4.7-high`):** [`qa/grok_icml_2027_audit.md`](qa/grok_icml_2027_audit.md)

| Question | Lane 1 (`personal-codex`) | Lane 2 (`cursor-ultra` `grok-4.7-high`) | Consensus |
|---|---|---|---|
| **ICML 2027 Ready Today?** | Not Ready (**Borderline Reject, 3/6**) | Not Ready (**Reject**) | **Not Ready (Reject – Borderline Reject)** |
| **After Exp 05 Finishes?** | **Borderline Accept (4/6)** if clean | **Reject – Borderline Reject** | **Still below Solid Accept** |
| **Award Paper?** | **No** | **No** | **No** |
| **Honest Venue Today** | Negative result + diagnostic | **TMLR** | **TMLR** unless cross-family + modern-corpus intervention added |
| **#1 Next GPU Run** | `Meta-Llama-3.1-8B` 2M replication + update-matched Qwen control | `Meta-Llama-3.1-8B` 2M replication (3 seeds) | **Exp 08a (step-matched Qwen) + Exp 08b (`Meta-Llama-3.1-8B` replication)** |
| **Highest Award-Upside Run** | Modern proof-faithful vs. degraded informalizations of the *same* theorems | Wave 2 Lean-checked filtered modern Mathlib v4.35.0 SFT arm (2M tokens) | **Connected fidelity -> downstream SFT intervention** |

**TLDR-end:** [lean4ai: exp07_results] Exp 04 harm is universal across all 7 MATH-500 subjects, driven by reasoning-length compression (−13.6%) and 73.3 forgotten base-correct items/seed (75.5% with extractable wrong answers), alongside a +70.2% optimizer-update confound (211 vs 124 steps); two-lane round-robin QA rates ICML 2027 as Not Ready (Reject–Borderline Reject today) and No for Award Paper.
