**Lean4AI has a credible negative result, a promising measurement problem, and an unresolved causal question. I would vote Borderline Reject at ICML 2027 today.**

## 1. Honest scientific assessment

| Dimension | My assessment |
|---|---|
| Importance of research question | 8/10 |
| Experimental rigor | 7/10 |
| Novelty | 5/10 |
| Causal understanding | 4/10 |
| Generalizability | 3/10 |
| Overall scientific contribution | **5/10** |

The strongest result is the [three-seed replication](https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results.md). I independently reproduced the reported benchmark scores from the saved predictions.

| Benchmark | Base | Lean SFT | NL SFT | Lean − NL |
|---|---:|---:|---:|---:|
| MATH-500 | 54.8% | 48.6% | 64.0% | **−15.4 pp** |
| GSM8K | 75.3% | 85.7% | 87.6% | −1.95 pp |

The MATH-500 difference has a 95% seed-level confidence interval of [−16.7, −14.1] percentage points. My additional paired bootstrap over 500 problems gives [−18.8, −12.1] percentage points, conditional on the three trained seeds.

**The negative result is convincing within this recipe. Its explanation remains unresolved.**

### Three weaknesses that would drive my review

**1. The training comparison has an overlooked optimization confound.** I checked the actual training logs.

| Training quantity | Lean | NuminaMath |
|---|---:|---:|
| Tokens | 2,000,000 | 2,000,000 |
| Examples | 6,750 | 3,962 |
| Optimizer updates | **211** | **124** |
| Warmup updates | 11 | 6 |

Lean receives **70% more optimizer updates**. Response-only loss masking also means equal total tokens need not imply equal supervised tokens.

Sources: [Lean training log](https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/lean_2M/seed_43/train_metrics.json) · [NL training log](https://github.com/brando90/lean4ai/blob/main/experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/results/runs/nl_2M/seed_43/train_metrics.json).

**2. The two scientific contributions remain disconnected.** The round-trip filter evaluates modern Mathlib informalizations. The downstream training experiments use a different corpus. You have yet to demonstrate that improving informalization fidelity improves downstream reasoning.

**3. The novelty bar is higher than the project assumes.** Your own [2024 public work](https://aitp-conference.org/2024/abstract/AITP_2024_paper_18.pdf) already investigated formal-proof informalization for natural-language reasoning. The new contribution must explain when and why transfer succeeds or fails.

The [survivor audit](https://github.com/brando90/lean4ai/blob/main/experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/results.md) is useful exploratory evidence. However, four consensus flags among 30 examples have a wide 95% interval of 5.3–29.7%. I calculated Fisher's exact two-sided p = 0.100 for the 4/15 versus 0/15 comparison. The apparent concentration deserves investigation. It is insufficient to establish a stub effect.

## 2. ICML 2027 readiness

My assessment follows the [official ICML 2027 review criteria](https://icml.cc/Conferences/2027/ReviewerInstructions), excluding manuscript quality as requested.

| Empirical package | Realistic tier |
|---|---|
| Today, through Experiments 04 and 06 | **Borderline Reject — 3/6** |
| Experiment 05 completes with ambiguous findings | Borderline Reject |
| Experiment 05 reveals consistent, interpretable transfer patterns | **Borderline Accept — 4/6** |
| Cross-family replication plus credible mechanism controls | Solid Accept |
| Generalizable mechanism plus successful intervention | Spotlight candidate |

**Today: Not ready.** A clean Experiment 05 completion alone does not guarantee acceptance.

### Why Experiment 05 is insufficient

The [preregistered mixture experiment](https://github.com/brando90/lean4ai/blob/main/experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/PREREG.md) has three interpretation problems.

- `mix_2M` versus `nl_1M` changes total training exposure and implies approximately 170 versus 63 optimizer updates.
- A nonsignificant difference within 1.5 percentage points cannot establish equivalence. Use a formal equivalence test.
- Multiple-choice option probabilities eliminate boxed-answer extraction failures. Option preferences, prompt sensitivity and task distribution remain potential confounds.

Preserve the preregistered analysis. Narrow its causal interpretation.

## 3. Outstanding Paper potential

**Currently, no. I would not nominate it.**

A finding that noisy, abstract theorem-proof supervision underperforms computational mathematics supervision on computational mathematics benchmarks is unsurprising.

An award-caliber contribution would establish a general principle such as:

> Formal mathematical supervision improves informal reasoning only when semantic fidelity and downstream task alignment satisfy identifiable conditions.

My proposed award-level empirical standard would require:

1. **Generalization** across at least three model families and multiple training budgets.
2. **Causal identification** through matched examples varying proof fidelity, task format and mathematical content independently.
3. **A successful intervention** that predictably reverses negative transfer or establishes a robust limitation despite strong controls.
4. **Prospective prediction** of transfer behavior on held-out models, corpora and benchmarks.
5. **Independent mathematical validation** of the fidelity filter, including both accepted and rejected examples.

A sufficiently general negative result could earn an award. The essential breakthrough is discovering a predictive principle that changes how researchers construct mathematical training data.

## 4. Highest-leverage experiments

| Rank | Experiment | Priority | Scientific value |
|---|---|---|---|
| 1 | **(a) Second model family replication** | 8/10 | Establish external validity |
| 2 | **(c) Modern, proof-faithful informalizations** | 8/10 | Connect fidelity to downstream transfer |
| 3 | **(d) Mechanism and forgetting analysis** | 8/10 | Explain the observed degradation cheaply |
| 4 | **(b) Full fine-tuning versus LoRA** | 5/10 | Establish robustness to adaptation method |

### #1 — Launch tonight on skampere1

**Meta-Llama-3.1-8B base, controlled two-arm replication.**

I would choose Llama over DeepSeek-Math because its general-purpose pretraining makes it a cleaner second-family comparison. Another Qwen size leaves the family-generalization objection intact.

| Arm | Tokens per seed | Seeds |
|---|---:|---|
| Untuned base | 0 | Evaluate once |
| Unfiltered Lean | 2M | 42, 43, 44 |
| NuminaMath-CoT | 2M | 42, 43, 44 |

**Total: six training runs, 12M training tokens.**

- LoRA rank 16, alpha 32, dropout 0.05, learning rate 2×10⁻⁵, bf16.
- Retokenize with Llama's tokenizer. Match optimizer updates using token-based batching and record supervised-token counts.
- Evaluate MATH-500 and GSM8K with both prompt formats, plus the 470-question MMLU Math evaluation.
- Freeze the protocol before examining results. Run the seed-42 pair first, then finish the remaining seeds irrespective of direction.
- Replicate the update-matched comparison on Qwen3-4B-Base to distinguish optimizer effects from model-family effects.

The most informative outcome would be a reversal across families. That would force a substantially more interesting scientific explanation.

### #2 — Modern corpus intervention

This has the **highest award-paper upside**.

Train Qwen3-4B-Base on four 2M-token arms with three seeds each.

1. Original informalizations.
2. Modern, unfiltered informalizations.
3. Modern, fidelity-filtered informalizations.
4. Non-Lean natural-language mathematical proofs matched for topic, length and proof style.

Retain NuminaMath as the computational control. For the strongest causal comparison, generate faithful and degraded informalizations of the **same underlying theorems**.

### #3 — Mechanism analysis, starting immediately

I already ran an exploratory analysis of the saved MATH-500 predictions using grader v2.1.

| Diagnostic | Problems |
|---|---:|
| Base solved | 274/500 |
| Base solved, all three Lean seeds failed | **46/274** |
| Of those, all three Lean seeds supplied extractable answers | **30/46** |
| Base failed, all three Lean seeds solved | 27/226 |
| All NL seeds solved, all Lean seeds failed | 42/500 |
| Reverse pattern | 6/500 |

This strengthens the evidence for genuine behavioral degradation beyond missing answers. It still cannot establish internal knowledge loss.

Next, classify these failures by mathematical topic, arithmetic error, reasoning error, truncation and answer extraction. Measure correct-answer log-probability changes on identical problems before and after training.

### #4 — Full fine-tuning

Defer it. Run the two principal arms on Qwen3-4B-Base, 2M tokens and three seeds, after resolving the optimization mismatch. Full fine-tuning currently answers a less important objection than corpus quality or model generalization.

---

**My recommendation:** Build the paper around **when and why formal mathematical knowledge transfers to informal reasoning**. The existing evidence supports a narrower negative result. The modern-corpus intervention is what could transform its scientific significance.

I verified the public records and independently regraded the saved predictions. Experiment 05 outcomes remain pending. I have not launched GPU training or used private results. The required private session-log append was blocked by the environment's approval policy.

**TLDR-end:** [lean4ai: ICML 2027 audit] Borderline Reject today, potentially Borderline Accept after Experiment 05. Launch Llama-3.1-8B replication tonight. The strongest path toward an award is a controlled demonstration of how informalization fidelity determines downstream transfer.