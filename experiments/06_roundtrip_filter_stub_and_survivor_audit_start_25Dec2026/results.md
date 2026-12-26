# Experiment 06 Results: Mathlib v4.35.0 Round-Trip Filter Stub-Exposure Stratification & Blinded Dual-Model Survivor Audit (12-25-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/results.md>

**Status:** DONE (12-25-2026)
**Last updated:** 12-25-2026 23:08 CST

**Bottom line:** Across all `200` Mathlib `v4.35.0` pilot declarations (`167/200 = 83.5%`, 95% Wilson CI `[77.7%, 88.0%]`, **Lean-checked**, no DT), truncated `def ... :=` stubs in `file_context` (`93/200`) do not statistically explain overall survival (`80/93 = 86.0%` stub-exposed vs. `87/107 = 81.3%` stub-free, `+4.7 pp`, two-sided Fisher exact `p = 0.446`), though Tier-1 definitional-equality survival is `+12.2 pp` higher when stubs are exposed (`64.5%` vs. `52.3%`, Fisher `p = 0.087`). In a blinded dual-model audit of `n = 30` stratified survivors (`15` stub-exposed, `15` stub-free, seed `42`; **reading**, not Lean-checked), `codex` (`gpt-6.3-astra`) and `agy` (`gemini-4-carbon-high`) agreed on `90.0%` of items overall (Cohen's `kappa = 0.6715`; proof validity `93.3%`, `kappa = 0.7115`), flagging **`4/30` (`13.3%`, 95% Wilson CI `[5.3%, 29.7%]`) consensus errors** (`A03, A24, A27, A28`, all four in `stub_exposed` items vs. `0/15` in `stub_free`) and **`7/30` (`23.3%`, `[11.8%, 40.9%]`) union errors** (`codex`: `4/30` statement errors, `4/30` proof errors; `agy`: `0/30` statement errors, `4/30` proof errors). Round-trip statement survival is therefore a useful automated fidelity proxy, not an error-free proof or statement oracle.

## 1. Structural Stratification (`n = 200`, Lean-checked, no DT)

Source: `audit_roundtrip_filter.py` -> `results/roundtrip_structural_audit.json` (`tests/test_audit_roundtrip.py`: `2/2` passed).

| Stratum | `n` | Survived (`tier1+tier2`) | Survival rate [Wilson 95% CI] | Tier 1 | Tier 2 | Round-1 survived | Round-2 repaired | Survivors w/ `possible_uncertainties_v2` |
|---|---|---|---|---|---|---|---|---|
| **All declarations** | `200` | `167` | `0.8350` `[0.7773, 0.8800]` | `116` (`58.0%`) | `51` (`25.5%`) | `153` | `14` (of `16` tried) | `99/167` (`59.3%`) |
| `stub_exposed` (`def ... :=` in `file_context`) | `93` | `80` | `0.8602` `[0.7754, 0.9165]` | `60` (`64.5%`) | `20` (`21.5%`) | `71` | `9` | `49/80` (`61.3%`) |
| `stub_free` | `107` | `87` | `0.8131` `[0.7289, 0.8756]` | `56` (`52.3%`) | `31` (`29.0%`) | `82` | `5` | `50/87` (`57.5%`) |

- **Stub-exposed vs. stub-free tests:** overall survival delta `+4.71 pp` (two-sided Fisher exact `p = 0.4463`); Tier-1 definitional-equality delta `+12.18 pp` (Fisher exact `p = 0.0870`).
- **Writer uncertainty flags:** `99/167` (`59.3%`) among survivors vs. `24/33` (`72.7%`) among non-survivors (Fisher exact `p = 0.1732`).
- **Totalized-convention exposure in formal statements (`n = 200`):** `Nat` subtraction (`4/200`, `2.0%`, `4/4` survived), division/inverse (`15/200`, `7.5%`, `11/15` survived), `Preorder` (`6/200`, `3.0%`, `2/6` survived — including known counterexample `p167`), `Subsingleton` (`0/200`).

## 2. Blinded Dual-Model Survivor Audit (`n = 30`, **reading**, no Lean check, no DT)

Stratified sample (`results/blinded_survivor_sample_30.jsonl`, seed `42`, `15` stub-exposed + `15` stub-free; round-trip tier and stub metadata stripped). Independently audited by `codex` (`gpt-6.3-astra`, read-only sandbox, cross-checked against local `mathlib4`) and `agy` (`gemini-4-carbon-high`), aggregated by `aggregate_audit.py` -> `results/survivor_audit_summary.json`.

| Judge / Consensus (**reading**) | Statement errors (`n=30`) | Proof errors (`n=30`) | Any error (`n=30`) [Wilson 95% CI] | `stub_exposed` any error (`n=15`) | `stub_free` any error (`n=15`) |
|---|---|---|---|---|---|
| `codex` (`gpt-6.3-astra`) | `4/30` (`13.3%`, `[5.3%, 29.7%]`) | `4/30` (`13.3%`, `[5.3%, 29.7%]`) | `7/30` (`23.3%`, `[11.8%, 40.9%]`) | `5/15` (`33.3%`; `4/15` proof) | `2/15` (`13.3%`; `0/15` proof) |
| `agy` (`gemini-4-carbon-high`) | `0/30` (`0.0%`, `[0.0%, 11.4%]`) | `4/30` (`13.3%`, `[5.3%, 29.7%]`) | `4/30` (`13.3%`, `[5.3%, 29.7%]`) | `4/15` (`26.7%`; `4/15` proof) | `0/15` (`0.0%`) |
| **Both judges (consensus)** | `0/30` | `3/30` (`A03, A24, A27`) | **`4/30` (`13.3%`)** (`A03, A24, A27, A28`) | **`4/15` (`26.7%`)** | **`0/15` (`0.0%`)** |
| **Either judge (union)** | `4/30` (`A11, A14, A28, A30`) | `5/30` | **`7/30` (`23.3%`)** | `5/15` (`33.3%`) | `2/15` (`13.3%`) |

- **Inter-rater agreement (`n = 30`):** overall clean `90.0%` (`kappa = 0.6715`); proof validity `93.3%` (`kappa = 0.7115`); statement faithfulness `86.7%` (`kappa = 0.0`, degenerate because `agy` flagged `0/30` statement errors while `codex` flagged `4/30` subtle missing-hypothesis/reversed-map errors after inspecting `mathlib4` definitions).
- **Concrete survivor errors found:** reversed categorical compositions (`A03`, `A27`), ill-typed composite `θ ∘ i` vs `i ∘ θ` (`A24`), reversed lax monoidal comparison map `μ` vs `δ` (`A28`), omitted `FinitaryExtensive` pullback / `ContinuousFunctionalCalculus` compactness & nonempty-spectrum hypotheses (`A11`, `A14`, `A30`), and claiming continuous functions into a commutative semiring form a ring (`A30`).

## Limitations

The `n = 30` semantic/proof audit is an LLM **reading** (not human mathematician review and not Lean proof-step verification). `codex` had read-only access to local `mathlib4` definitions, which likely explains why it caught `4/30` subtle definition-omission errors in statements that `agy` did not flag.

**TLDR-end:** [lean4ai: exp06_roundtrip_audit] Structural stratification of the `200` Mathlib `v4.35.0` declarations shows `def ... :=` stubs do not explain overall survival (`86.0%` vs. `81.3%`, Fisher `p = 0.446`, Lean-checked), while a blinded dual-model audit (`n = 30`, **reading**, `kappa = 0.67`) reveals `13.3%` consensus (`23.3%` union) statement/proof errors still slipping past statement-only round-trip filtering, concentrated in `stub_exposed` items (`4/15` vs. `0/15`).
