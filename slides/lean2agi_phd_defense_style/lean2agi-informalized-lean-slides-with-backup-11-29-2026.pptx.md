# lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx — slide text

**TLDR:** Auto-generated slide-by-slide text outline of the deck next to this file,
so the deck is readable, greppable and diffable inside Cursor. **Do not edit by hand**
— edit the deck and re-run `~/agents-config/scripts/sync_slide_decks.py`.

- source: `lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx`
- source-sha256: `19ab275a37028dbd01d78f6b10c5de5a16227ca65aef491383dea628a32bad7f`
- slides: 15
- rendered PDF: `lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx.pdf`
- freshness gate: `.slide-sync.json` at the repo root (authoritative)
- generator: `~/agents-config/scripts/sync_slide_decks.py`

---

## Slide 1

- STANFORD RESEARCH TALK · NOVEMBER 29, 2026

- Does Training on Informalized Lean Proofs
- Improve Natural-Language Math in LLMs?
- Mostly Negative Results, and a Lean-Checked Fidelity Filter

- Brando Miranda (Stanford University)  ·  Soonho Kong (Amazon Web Services)  ·  Zhizhen Qin (Amazon Web Services)

- LLMs = Large Language Models  |  Public-safe record (withheld 2024 industry scores omitted pending approval)

- Target publication path (locked 11-27-2026): Stanford Library technical report first, then Transactions on Machine Learning Research (TMLR).
- Public repository & verified paper: github.com/brando90/lean4ai  (latex_paper/lean2agi_tmlr_2026/, commit 0ca10de; 10 main + 5 backup slides).
- Evidence discipline: Every metric labeled Lean-checked, benchmark score, or reading; no differential testing (no DT) in public runs.

> **Speaker notes:** Title Slide — Date: 11-29-2026.
> Paper: "Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter".
> Confirmed authors (locked 11-27-2026): Brando Miranda (first author, Stanford University, brando9@stanford.edu), Soonho Kong (Amazon Web Services, AWS), Zhizhen Qin (AWS).
> Pending invitations (omitted from author block until confirmed): Joseph Rotella (Northeastern University), Leonardo de Moura.
> CS 197 student authorship vs. acknowledgment remains an open decision; standalone CS 197 paper (latex_paper/lean4agi_cs197/) lists Brando Miranda senior/last and targets Stanford Library.
> Privacy boundary: 2024 AWS internship benchmark scores and proprietary 8B model tables remain withheld pending written approval from Soonho Kong and Zhizhen Qin.
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf (commit 0ca10de), https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md, https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/qa.md.

## Slide 2

- Prior informalization pipelines lack verified semantic
- fidelity and rely on stale or compile-only checks

- THE PROBLEM

- Informalization = converting Lean 4 proofs to natural-language problem-solution text. No differential testing (no DT).

- Takeaway: Lean compilation checks syntax and types, not translation equivalence; modern Mathlib also drifted 18.3% from 2023 names.

- Sources: brando90/agi4lean (experiments/03_passk_small_models, Lean-checked); lean4ai experiments/lean_to_nl_modern_pilot_2026/; RESULTS.md (commit 0ca10de).

- 94.5%  (99.1% MiniF2F)

- Mismatched-task ProofNet gold statements that still compile under Lean checking (exact match <= 0.3% at pass@1; Lean-checked, no DT).

- 18.3%  (9,130 / 50,021)

- Legacy 2023 Hugging Face formal split rows (Oct 2023 Mathlib, Lean v4.2.0-rc4) renamed or removed by Mathlib v4.35.0 (9,129/50,020 distinct); 1.5% (742) deprecated.

- Three strict evidence labels used throughout this study (compile rate ≠ mathematical gain)

- 1 · Lean-checked

- Lean 4 actually compiles or proves equivalence (compile pass@k, round-trip survival). Proves type-checking or statement equivalence only.

- 2 · Benchmark score

- Answer accuracy against a key on Hendrycks MATH, Grade School Math 8K (GSM8K), Putnam-AXIOM, or Massive Multitask Language Understanding (MMLU) subsets.

- 3 · Reading

- A human or Large Language Model (LLM) reads text for plausibility. Useful as pre-screen only; never reported as a verified pass rate.

> **Speaker notes:** The Problem.
> 1) Compile-only checks fail to distinguish correct from unrelated translations: in the companion autoformalization study (brando90/agi4lean, experiments/03_passk_small_models/; Chan et al. 2025 arXiv:2502.15795), 94.5% of ProofNet gold statements taken from a different task still compile (99.1% on MiniF2F), while exact match with the true gold statement is at most 0.3% at pass@1 (Lean-checked, no DT).
> 2) Legacy 2023 Hugging Face formal split (Oct 2023 Mathlib, Lean v4.2.0-rc4) has drifted: across 50,021 rows (50,020 distinct names; 1 duplicate 'aux'), 9,130 rows (9,129 distinct, 18.3%) no longer exist in Mathlib v4.35.0 and 742 (1.5%) are deprecated.
> 3) Evidence discipline: every metric is tagged Lean-checked, benchmark score, or reading, and all public results here are no DT (no differential testing).
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md, https://github.com/brando90/lean4ai/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md.

## Slide 3

- Headline result: compile rates reach 99.5% trivially,
- while round-trip Lean filtering keeps 83.5% (167/200)

- HEADLINE RESULT

- All public 2026 measurements are Lean-checked with no differential testing (no DT). Downstream fine-tuning on survivors not yet run.

- Takeaway: Round-trip Lean verification yields 83.5% survival (an automated fidelity proxy pending human audit); 2024 fine-tuning claims remain withheld.

- Sources: brando90/agi4lean (03_passk_small_models); lean4ai experiments/qwen3_repro_2026_11_01/ & lean_to_nl_modern_pilot_2026/ (commit 0ca10de).

- What the evidence shows & caveats

- Compile ≠ faithful: Qwen3-8B-Base hits 0.995 compile pass@100 on ProofNet-v3 (183 tasks), yet mismatched gold statements compile 94.5% of the time.
- Round-trip survival: 167/200 (83.5%, 95% Wilson confidence interval [CI: 77.7%, 88.0%], p-val=n/a) Mathlib v4.35.0 statements survive blind re-formalization (fidelity proxy).
- Caveat 1 (scope): The round-trip filter checks theorem statements only, not informal proof steps, and uses a single re-formalization attempt (+1 compile repair).
- Caveat 2 (training): Exploratory 2024 Amazon Web Services (AWS) fine-tuning tables remain withheld pending approval; no controlled modern training run exists yet.

_(1 image on this slide)_

> **Speaker notes:** Headline Result.
> Left panel: Mismatched ProofNet gold compiles 94.5%, mismatched MiniF2F gold compiles 99.1%, exact match at pass@1 <= 0.3% (brando90/agi4lean experiments/03_passk_small_models/, Lean-checked, no DT). Qwen3-8B-Base compile pass@100 on ProofNet-v3 test (183 tasks, N=100, Lean 4.15 + Mathlib, no DT) is 0.995 (99.5%).
> Right panel: Modern Mathlib v4.35.0 round-trip pilot (n=200 statements, Lean-checked, no DT): 116 Tier 1 (definitional equality, 58.0%) + 51 Tier 2 (aesop/simp_all equivalence, 25.5%) = 167/200 (83.5%, 95% Wilson confidence interval [77.7%, 88.0%], p-val=n/a).
> 2024 industry fine-tuning evaluations remain mostly negative and withheld pending written approval from Soonho Kong and Zhizhen Qin.
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 4

- Method: blind re-formalization with file context
- and Lean 4 equivalence checking

- METHOD

- Replaces prose reading and compile-only checks with machine-checked statement equivalence in Mathlib v4.35.0 (no DT).

- Takeaway: Requiring blind re-formalization plus definitional or tactic equivalence turns statement fidelity into a Lean-checked gate.

- Sources: latex_paper/lean2agi_tmlr_2026/sections/method.tex; experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/README.md (commit 0ca10de).

- 1 · File-context informalization

- Input: Mathlib v4.35.0 theorem + compact file extract (open namespaces, variable binders, local defs).
- Output: natural-language statement + proof; strict no-Lean-code rule.

- ►

- 2 · Blind re-formalization

- A second model sees ONLY the natural-language statement and file extract (never the original Lean theorem).
- If compilation fails, one compiler-error repair round is allowed.

- ►

- 3 · Lean 4 equivalence check

- Lean compares original vs. re-formalized statement in Mathlib v4.35.0:
- • Tier 1: definitional equality.
- • Tier 2: aesop or simp_all proof.

- What counts as causal evidence for downstream natural-language math gain (missing from 2024 runs)

- Matched controls & seeds: Identical optimization recipe across >= 2 seeds (e.g., 42, 43, 44) beating BOTH the untouched base model and a matched-size natural-language math corpus.
- Direct corpus filtering: The Lean-checked round-trip filter must be applied directly to the training text used for fine-tuning (not only a 200-item pilot).
- License & toolchain hygiene: Claude-informalized corpora require a terms check (banned for Amazon model training 01-09-2025); public candidate is AI4M/leandojo-informalized or modern Mathlib.

> **Speaker notes:** Method — Lean-Checked Round-Trip Fidelity Filter.
> Step 1: Writer receives the Lean declaration, source proof, and compact file context extract (covering opens, variables, local definitions) so missing context does not force guessing. Early 2024 prompts leaked Lean syntax until explicitly forbidden; prompts were not systematically tuned.
> Step 2: An independent model (without seeing the original Lean statement) writes a new Lean 4 statement from the English text + file extract, with at most 1 compiler-error repair round.
> Step 3: Lean 4 checks equivalence in Mathlib v4.35.0: Tier 1 = definitional equality; Tier 2 = automated equivalence via aesop or simp_all. Round-trip survival is an automated fidelity proxy pending human audit (weak automation can miss true paraphrases, while shared Mathlib names can hide an English definition error, as in survivor p167); proof steps are not checked.
> Downstream evidence criteria: matched no-Lean natural-language control + untouched base + recorded hyperparameters + multiple seeds + license-clean data.
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/README.md.

## Slide 5

- Result 1: ProofNet-v3 compile pass@100 reaches 0.967–0.995,
- proving syntax type-checking rather than semantic fidelity

- RESULT · COMPILE

- 183 test tasks (UDACA/proofnet-v3-lean4), N = 100 samples/task, T = 0.7, top-p = 0.95, Lean 4.15 + Mathlib (Lean-checked, no DT).

- Takeaway: Near-ceiling ProofNet compile pass@100 reflects Lean type-checking leniency (mismatched gold compiles 94.5%), not math gain.

- Sources: experiments/qwen3_repro_2026_11_01/README.md; experiments/RESULTS.md; brando90/agi4lean 03_passk_small_models/ (commit 0ca10de).

| Model | pass@1 | pass@10 | pass@100 | >= 1 pass |
| --- | --- | --- | --- | --- |
| Qwen3-1.7B-Base | 0.156 | 0.582 | 0.967 | 177/183 |
| Qwen3-4B-Base | 0.234 | 0.756 | 0.989 | 181/183 |
| Qwen3-8B-Base | 0.186 | 0.657 | 0.995 | 182/183 |

- Controls & retracted batch audit (11-01-2026)

- Gold compile control: 183/183 gold ProofNet-v3 statements compile under this exact checker.
- Mismatched-task control: 94.5% ProofNet / 99.1% MiniF2F mismatched gold statements still compile; pass@1 exact match <= 0.3% (agi4lean).
- Retracted 11-01-2026 batch: Morning run misattributed errors due to 1-line header offset, duplicate names, and unclosed comments; fixed and verified 1-by-1 (48/48, 48/48, 78/78).
- Scope & uncertainty: Point estimates only (95% CIs not computed in source); Lean 4.15, not v4.35.0.

_(1 image on this slide)_

> **Speaker notes:** Result 1 — ProofNet-v3 Compile pass@k.
> Benchmark: UDACA/proofnet-v3-lean4 test split, 183 tasks, N=100 samples/task, 3-shot prompt, T=0.7, top_p=0.95, top_k=50, max 512 new tokens, Brain Floating Point 16 (bf16), vLLM 0.21, seed 42, Lean 4.15.0 + Mathlib, skampere1 A100-80GB (free hardware, no paid Application Programming Interface [API], no DT).
> Point estimates (unbiased pass@k, Chen et al. 2021; 95% CIs not computed in source):
> - Qwen3-1.7B-Base: pass@1 0.156, pass@5 0.428, pass@10 0.582, pass@50 0.891, pass@100 0.967, 177/183 tasks >= 1 pass.
> - Qwen3-4B-Base: pass@1 0.234, pass@5 0.589, pass@10 0.756, pass@50 0.977, pass@100 0.989, 181/183 tasks >= 1 pass.
> - Qwen3-8B-Base: pass@1 0.186, pass@5 0.493, pass@10 0.657, pass@50 0.941, pass@100 0.995, 182/183 tasks >= 1 pass.
> Gold checker control: 183/183 compile.
> Retracted morning 11-01-2026 batch fixed after resolving batched line-offset, namespace collision, and open-comment bugs; spot-check agreement 1.7B 48/48, 4B 48/48, 8B 78/78.
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/qwen3_repro_2026_11_01/README.md, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 6

- Result 2: Lean-checked round-trip filtering retains
- 167 of 200 modern Mathlib v4.35.0 statements (83.5%)

- RESULT · FIDELITY

- 95% Wilson confidence interval [77.7%, 88.0%], p-val = n/a (Lean-checked, no DT). Automated fidelity proxy pending human audit.

- Takeaway: Adding surrounding file context and Lean equivalence verification yields 83.5% round-trip survival (fidelity proxy), replacing LLM readings.

- Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; file_context_roundtrip/README.md; RESULTS.md (commit 0ca10de).

- Pilot findings, superseded reading & limits

- Compile pre-filter: 245/299 stratified Mathlib v4.35.0 candidates (81.9%) compiled with sorry; the first 200 formed the pilot.
- File context fixes omissions: Without surrounding file context, 157/200 pairs carried uncertainty flags; compact extracts supply needed opens and defs.
- Supersedes LLM reading: An earlier model reading judged 196/200 statements OK (189/200 proofs OK); replaced by this Lean check.
- Two-sided filter limits: 29 unproved cases may reflect weak tactics (aesop/simp_all), while named Mathlib predicates can hide prose errors (e.g., p167).
- What is NOT verified yet: No check on informal proof text, no human audit yet, and no fine-tuning run on the 167 survivors.

_(1 image on this slide)_

> **Speaker notes:** Result 2 — Modern Mathlib v4.35.0 Round-Trip Fidelity Pilot.
> Stratified sample across 27 Mathlib areas (3-30 source lines, seed 2349, theorems unseen in 2023 LeanDojo Benchmark 4): 245/299 (81.9%) compiled with sorry; first 200 compiling declarations used.
> Round-trip with compact file context (Lean v4.35.0, no DT):
> - Tier 1 (definitional equality): 116/200 (58.0%)
> - Tier 2 (aesop/simp_all equivalence): 51/200 (25.5%)
> - Total surviving: 167/200 = 83.5%, 95% Wilson CI [77.7%, 88.0%], p-val=n/a.
> - Non-surviving: 29 equivalence not proved (14.5%), 3 timeouts (1.5%), 1 did not compile (0.5%).
> Note on p167 (IsRightContinuous.inv₀, reading): English gloss misstated right-continuity on arbitrary preorders while blind re-formalization restored IsRightContinuous, so 83.5% [77.7%, 88.0%] measures round-trip survival (fidelity proxy), not certified English fidelity.
> Earlier model-reading audit (196/200 statement_ok, 3 unsure, 1 no; 189/200 proof_ok, 11 partly) is labeled reading and superseded by the Lean check.
> Pilot cost noted in repo: ~1.1M subagent tokens (~5k tokens per kept pair) for the initial writing/reading pilot, plus ~0.9M subagent tokens and 9 Codex CLI calls for the file-context round-trip phase.
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 7

- Result 3: 18.3% of 2023 LeanDojo theorem names are gone
- in Mathlib v4.35.0, and 69.6% of v4.35.0 is unseen

- RESULT · STALENESS

- 50,021 legacy Hugging Face rows (50,020 distinct; Lean v4.2.0-rc4) vs. 264,717 Mathlib v4.35.0 theorems (Benchmark 4).

- Takeaway: Sample new informalization corpora directly from current Mathlib v4.35.0+ rather than 2023 LeanDojo dumps.

- Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; audit_summary.json; mathlib_v4.35.0_totals.txt (commit 0ca10de).

- Practical consequences for scaling

- 33 minor Lean releases: 2023 LeanDojo Benchmark 4 used Lean v4.2.0-rc4 (Oct 2023 Mathlib); current pilot uses Lean v4.35.0.
- Empty Hugging Face field: All 50,021 entries in akjadhav/leandojo-lean4-formal-informal-strings-split carry formal names only with empty informal strings.
- Pre-filter compile drops 18%: Pretty-printed standalone signatures fail elaboration 18.1% of the time (54/299 dropped before writing).
- Scaling recipe: Extract directly from Mathlib v4.35.0+ (184,248 unseen theorems), compile-check with sorry first, then run round-trip filtering.

_(1 image on this slide)_

> **Speaker notes:** Result 3 — Mathlib v4.35.0 Staleness Audit.
> LeanDojo Benchmark 4 (Zenodo 10114185, created 2023-11-06, Mathlib commit 3ce43c18f614b76e161f911b75a3e1ef641620ff, Lean v4.2.0-rc4).
> Two distinct sets are measured in dump_old_names_and_candidates.lean:
> 1) HF akjadhav/leandojo-lean4-formal-informal-strings-split (hf_names.txt: 47,382 train + 1,344 val + 1,295 test = 50,021 rows; 50,020 distinct names due to 1 duplicate 'aux'; empty informal fields across all rows):
> - 40,149 / 50,021 rows (80.3%) still exist (name only; statements may still differ)
> - 742 / 50,021 rows (1.5%) exist but are deprecated
> - 9,130 / 50,021 rows (9,129 / 50,020 distinct; 18.3%) no longer exist (renamed or removed)
> 2) Full Oct 2023 LeanDojo Benchmark 4 name list (bm_names.txt) checked against 264,717 public non-deprecated theorems in Mathlib v4.35.0: 80,469 (30.4%) share a name in the full 2023 benchmark; 184,248 (69.6%) are new/unseen.
> Source: https://github.com/brando90/lean4ai/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md.

## Slide 8

- Historical Stanford CS 197 runs: small-sample category
- tables and one preliminary QLoRA pilot (kept separate)

- HISTORICAL

- Computer Science 197 (CS 197) = Stanford research course. Benchmark scores are answer accuracy against a key (no Lean check, no DT).

- Takeaway: Historical CS 197 studies are small-sample or preliminary and cannot substitute for a controlled scaling experiment.

- Sources: latex_paper/lean4agi_cs197/; experiments/lean2agi_tmlr_2026/qa.md & mega_prompt.md (commit 0ca10de).

- Writeup A · In-Repo CS 197 Paper (Jadhav et al.)

- Authors & path: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda (senior/last) in latex_paper/lean4agi_cs197/.
- Models & corpora: Gemma-7B and Mistral-7B fine-tuned on Mistral-7B informalization (250,991 tokens); GPT-3.5 on Claude-3 informalization (101,256 tokens, src/lean4agi/).
- Evidence status: Per-category MATH tables have small category sample sizes (~6 to 26 tasks); downgraded in 2026 review as unreliable.
- Publication target: Standalone Stanford Library technical report once finished; NOT merged into the joint TMLR paper.

- Writeup B · June 2024 CS 197 Report (Mlauzi et al.)

- Authors & data: Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh (06-14-2024); Llama 3 8B Quantized Low-Rank Adaptation (QLoRA) on public AI4M/leandojo-informalized.
- Hendrycks MATH (prelim.): 15.2% base  ->  18.3% informalized  vs.  10.4% raw formal traces (benchmark score, single-run preliminary).
- MMLU College Math: 38% base  ->  41% informalized  vs.  34% formal (benchmark score, preliminary; MMLU = Massive Multitask Language Understanding).
- Critical boundary: An unrelated collaborator QLoRA pair in private internship logs used a different split and stays withheld; never merge the two.

> **Speaker notes:** Historical CS 197 Writeups (kept strictly separate).
> Writeup A: latex_paper/lean4agi_cs197/ ("Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration"). Authors locked 11-27-2026: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda (senior/last). Models: Gemma-7B, Mistral-7B, GPT-3.5; datasets in src/lean4agi/ (~251k tokens Mistral, ~101k tokens Claude). MATH category differences have 6-26 tasks per category, unreliable.
> Writeup B: Drive PDF dated 06-14-2024 (Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh). Llama 3 8B with Unsloth QLoRA on public AI4M/leandojo-informalized (DeepSeekMath-7B-Instruct). Authors explicitly call MATH (15.2% -> 18.3% vs 10.4%) and MMLU college math (38% -> 41% vs 34%) preliminary.
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/qa.md, https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/mega_prompt.md.

## Slide 9

- Withheld 2024 industry runs and structural confounds
- block positive causal claims in the public record

- WITHHELD & LIMITS

- All 2024 industry internship scores remain out of this public repository until Soonho Kong and Zhizhen Qin approve release in writing.

- Takeaway: Without a matched no-Lean control, recorded hyperparameters, and corpus filtering, 2024 runs do not isolate a data effect.

- Sources: latex_paper/lean2agi_tmlr_2026/sections/experiments.tex & limitations.tex; experiments/RESULTS.md (commit 0ca10de).

| 2024 Industry Evaluation (Held Back) | Public Release Status |
| --- | --- |
| Qwen2-1.5B on informalized corpora | Omitted pending approval |
| Llama 3.1 8B on informalized corpora | Omitted pending approval |
| Smaller open-weight runs & recipe tests | Omitted pending approval |
| Proprietary 8B model (two setups) | Omitted pending approval |

- Release boundary (11-27-2026 lock)

- Archive handoff clarified: The 11-01-2026 collaborator archive contains tables, plots, and writeups (not a raw training corpus).
- If approval is declined: Withheld tables are dropped permanently rather than paraphrased.

- Five structural confounds across the 2024–2026 record

- 1 · Missing no-Lean & seed controls: No 2024 run matched the training recipe without Lean-derived text; no random seed was repeated.
- 2 · Unrecorded recipes: Learning rates, batch sizes, and epochs for main Qwen2-1.5B and Llama 3.1 8B runs were not preserved.
- 3 · Unfiltered training text: The round-trip filter has never run on any fine-tuning corpus; 167/200 covers statements in the pilot only.
- 4 · Proprietary 8B & terms limits: The proprietary 8B evaluation lacked a no-Lean control; 3 Claude-derived corpora need a terms check (banned on Amazon models 01-09-2025).
- 5 · Toolchain mismatch: ProofNet compile rates used Lean 4.15, whereas the round-trip fidelity pilot used Mathlib v4.35.0.

> **Speaker notes:** Withheld 2024 Industry Evaluation & Confounds.
> Strict privacy boundary: zero AWS internship accuracies, zero standard errors, zero private corpus sizes, and zero internal model codenames.
> Private draft headline: fine-tuned models did not establish a consistent gain on natural-language math (GSM8K, MATH, OlympiadBench, Putnam-AXIOM, Putnam-lambda, MMLU subsets), and the proprietary 8B evaluation lacked a control omitting informalized Lean data.
> Confounds: missing no-Lean control, single seed, unrecorded hyperparameters, round-trip filter not applied to training data, Claude terms check unresolved, Lean 4.15 vs v4.35.0 mismatch.
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/mega_prompt.md.

## Slide 10

- Synthesis & next steps: publish honest fidelity bounds,
- secure clearances, and run one license-clean control

- SYNTHESIS & NEXT STEPS

- Publication order locked 11-27-2026: Stanford Library technical reports first, then TMLR for the joint paper only.

- Sources: latex_paper/lean2agi_tmlr_2026/; experiments/lean2agi_tmlr_2026/qa.md; experiments/pantograph_sft_scaling_2026/ (commit 0ca10de).

- What the public evidence supports today

- Compile ≠ faithful: Mismatched ProofNet gold compiles 94.5%; Qwen3-8B hits 0.995 pass@100.
- Round-trip filter works: 167/200 (83.5% [77.7%, 88.0%]) Mathlib v4.35.0 statements survive.
- Dual LaTeX & PDFs ready: latex_paper/lean2agi_tmlr_2026/ compiles TMLR, arXiv, and Stanford Portable Document Format (PDF) drafts.

- What remains open / unverified

- Collaborator gates: Amazon Web Services (AWS) table clearance (Soonho Kong, Zhizhen Qin) & pending invites (Joseph Rotella, Leonardo de Moura).
- Proof & human checks: Round-trip covers statements only; 167 survivors have no human check yet.
- Downstream gain: No controlled run yet; separate Pantograph supervised fine-tuning (SFT) scaling plan has 0 runs.

- 1

- Clearances & author locks

- Request written AWS table decision (publish vs. drop) and confirm Joseph Rotella, Leonardo de Moura, and Computer Science 197 (CS 197) student roles.

- 2

- Stanford Library → TMLR

- Polish & deposit standalone CS 197 report (latex_paper/lean4agi_cs197/) and public joint technical report, then submit joint paper to TMLR.

- 3

- Post-defense controlled run

- On non-Claude AI4M/leandojo-informalized or filtered v4.35.0: base vs. filtered informal vs. matched natural-language math, seeds 42/43/44.

- Thank you — Questions?   |   github.com/brando90/lean4ai

> **Speaker notes:** Synthesis & Next Steps.
> Verified today: compile rates fail as a fidelity signal (94.5% mismatched compile); Lean-checked round-trip filter retains 167/200 (83.5% [77.7%, 88.0%]) modern Mathlib v4.35.0 statements; public modular LaTeX and PDFs committed at 0ca10de.
> Open: written AWS table approval; Joseph Rotella and Leonardo de Moura confirmations; CS 197 student authorship decision; human audit and controlled downstream training on license-clean corpora (AI4M/leandojo-informalized or filtered Mathlib v4.35.0, seeds 42/43/44, no-Lean NL math control).
> Separate Pantograph SFT scaling study (experiments/pantograph_sft_scaling_2026/) remains unstarted (~318 A100 hours).
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/qa.md.

## Slide 11

- Backup summary: compile checks miss translation errors;
- round-trip Lean filtering preserves 83.5% of modern statements

- BACKUP · 1/5

- Executive takeaways from the public joint Lean-to-natural-language paper (details in BACKUP · 2/5 through BACKUP · 4/5).

- Bottom line: Replace compile-only heuristics with Lean-checked round-trip equivalence and controlled, license-clean ablations.

- Sources: latex_paper/lean2agi_tmlr_2026/ (commit 0ca10de); experiments/RESULTS.md. CI = confidence interval; DT = differential testing.

- 1 · Headline claim

- Public 2024–2026 evidence does not establish that informalized Lean training improves natural-language math; compile checks fail as a fidelity proxy (94.5% mismatched compile, BACKUP · 2/5).

- 2 · Mechanism & staleness

- Because Lean type-checking accepts unrelated statements and 18.3% of 2023 Hugging Face formal rows (9,129/50,020 distinct names) vanished by Mathlib v4.35.0, legacy dumps add drift and noise (BACKUP · 3/5).

- 3 · Mitigation (round-trip filter)

- Supplying compact file context, blindly re-formalizing natural language into Lean 4, and proving definitional or automated equivalence retains 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], Lean-checked, no DT; BACKUP · 3/5).

- 4 · Boundary conditions

- Round-trip survival is a statement-only automated fidelity proxy (no human audit, proof check, or supervised fine-tuning yet); 2024 Amazon Web Services (AWS) scores remain withheld without no-Lean controls (BACKUP · 4/5).

> **Speaker notes:** Backup 1/5 — Main Takeaways (standalone executive summary; no raw tables, points to BACKUP 2/5–4/5).
> 1) Headline claim: 2024 industry runs remain withheld and confounded; compile-only checks accept 94.5% of mismatched ProofNet statements, so compile success is not semantic fidelity (BACKUP 2/5).
> 2) Mechanism & staleness: 18.3% (9,130/50,021 Hugging Face rows; 9,129/50,020 distinct names) of 2023 LeanDojo theorem names no longer exist in Mathlib v4.35.0, and 69.6% (184,248/264,717) of modern Mathlib theorems are unseen in the full 2023 benchmark list (BACKUP 3/5).
> 3) Mitigation: Lean-checked round-trip fidelity filter retains 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], no DT) as a Lean-checked round-trip survival rate (fidelity proxy pending human audit; see p167 note in BACKUP 3/5).
> 4) Boundary condition: checks statements only, not proofs; no human audit or controlled downstream training yet; 2024 AWS scores omitted pending approval (BACKUP 4/5).
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 12

- Result 1: compile pass@100 reaches 0.967–0.995 on ProofNet-v3
- while mismatched gold statements compile 94.5% of the time

- BACKUP · 2/5

- All numbers Lean-checked with no differential testing (no DT). Higher pass@k = more compiling outputs, NOT translation accuracy.

- Bottom line: Syntax/type compilation saturates near 1.0 by k=100 while pass@1 exact match against true gold stays <= 0.3%.

- Sources: experiments/qwen3_repro_2026_11_01/README.md; experiments/RESULTS.md; brando90/agi4lean 03_passk_small_models/ (commit 0ca10de).

| Model (ProofNet-v3 test, 183 tasks) | pass@1 | pass@5 | pass@10 | pass@50 | pass@100 | Tasks >= 1 pass (gold) |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-1.7B-Base (N=100, Lean 4.15) | 0.156 | 0.428 | 0.582 | 0.891 | 0.967 | 177/183 (gold 183/183) |
| Qwen3-4B-Base (N=100, Lean 4.15) | 0.234 | 0.589 | 0.756 | 0.977 | 0.989 | 181/183 (gold 183/183) |
| Qwen3-8B-Base (N=100, Lean 4.15) | 0.186 | 0.493 | 0.657 | 0.941 | 0.995 | 182/183 (gold 183/183) |

- Negative control: compile ≠ semantic match

- Mismatched-task ProofNet: 94.5% of gold statements from a different ProofNet task pass Lean compilation (agi4lean, Lean-checked, no DT).
- Mismatched-task MiniF2F: 99.1% pass Lean compilation across wrong tasks.
- Exact match vs. compile: pass@1 exact match with the true gold statement is <= 0.3% (reported separately from the 94.5% mismatched-task compile rate).

- Checker audit & uncertainty caveat

- Retracted 11-01-2026 run: Morning batch mischarged syntax errors across lines; fixed with line-offset tracking, per-candidate namespaces, and #print sentinels.
- One-by-one verification: Independent single-file re-checks matched batched verdicts: 1.7B 48/48, 4B 48/48, 8B 78/78.
- Uncertainty disclosure: Point estimates reported from unbiased estimator; 95% confidence intervals not yet computed in source record.

> **Speaker notes:** Backup 2/5 — Core Result 1 (standalone): Compile Success Is Not Semantic Fidelity.
> ProofNet-v3 (UDACA/proofnet-v3-lean4, test split, 183 tasks, N=100 samples/task, T=0.7, top_p=0.95, top_k=50, max 512 new tokens, Brain Floating Point 16 [bf16], vLLM 0.21, seed 42, Lean 4.15.0 + Mathlib, no DT).
> Gold checker control: 183/183 compile.
> Negative control (brando90/agi4lean experiments/03_passk_small_models/): 94.5% of mismatched ProofNet gold statements compile (99.1% on MiniF2F); exact match <= 0.3% at pass@1.
> Retracted morning 11-01-2026 batch replaced after fixing batched checker; 1-by-1 re-check matches 48/48 (1.7B), 48/48 (4B), 78/78 (8B).
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/qwen3_repro_2026_11_01/README.md, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 13

- Result 2: Lean-checked round-trip filtering keeps 167/200 (83.5%)
- modern Mathlib statements; 18.3% of 2023 names vanished

- BACKUP · 3/5

- All checks in Lean / Mathlib v4.35.0 (Lean-checked, no differential testing [no DT]). Survival is an automated fidelity proxy pending human audit.

- Bottom line: File-context informalization + blind Lean equivalence checks yield 83.5% [77.7%, 88.0%] round-trip survival on unseen v4.35.0 theorems.

- Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; file_context_roundtrip/README.md; RESULTS.md (commit 0ca10de).

| Round-trip outcome (n=200) | Count | Share | Status / Notes |
| --- | --- | --- | --- |
| Tier 1: Definitional equality | 116 / 200 | 58.0% | Survives (Lean-checked) |
| Tier 2: aesop / simp_all equiv. | 51 / 200 | 25.5% | Survives (Lean-checked) |
| Equivalence not proved | 29 / 200 | 14.5% | Fails (may be tactic limit) |
| Timeout | 3 / 200 | 1.5% | Fails (automation cap) |
| Did not compile | 1 / 200 | 0.5% | Fails (1 repair allowed) |

- Combined survival: 167 / 200 = 83.5% [95% Wilson CI: 77.7%, 88.0%]

- Scope & test: p-val = n/a (CI covers round-trip survival, not certified English fidelity; named predicates like p167 can hide prose errors; CI = confidence interval).
- Superseded reading: Earlier Large Language Model (LLM) reading (196/200 OK) replaced by this Lean check; statements only.

| Mathlib v4.35.0 Staleness Audit | Count | Share |
| --- | --- | --- |
| 2023 HF rows: exist (non-depr.) | 40,149 / 50,021 | 80.3% |
| 2023 HF rows: deprecated | 742 / 50,021 | 1.5% |
| 2023 HF rows: renamed/removed | 9,130 / 50,021 | 18.3% |
| v4.35.0: in full 2023 benchmark | 80,469 / 264,717 | 30.4% |
| v4.35.0: new / unseen theorems | 184,248 / 264,717 | 69.6% |

- Sampling & context takeaways

- Pre-filtering & HF populations: 245/299 (81.9%) compiled with sorry; Hugging Face (HF) rows span 50,020 distinct names (9,129 missing), vs. full benchmark name list (80,469/264,717).
- File context matters: Drops uncertainty flags seen when writers only saw isolated declarations (157/200 flagged without context).

> **Speaker notes:** Backup 3/5 — Core Result 2 (standalone): Lean-Checked Round-Trip Fidelity Filter & Mathlib Staleness.
> Round-trip outcome (200 stratified Mathlib v4.35.0 theorems unseen in 2023 benchmark, Lean-checked, no DT):
> 116 Tier 1 (definitional equality, 58.0%) + 51 Tier 2 (aesop/simp_all, 25.5%) = 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], p-val=n/a). Non-surviving: 29 equivalence not proved (14.5%), 3 timeouts (1.5%), 1 compile failure (0.5%). Note (p167, reading): English gloss misstated right-continuity on arbitrary preorders while re-formalization restored IsRightContinuous, so 83.5% [77.7%, 88.0%] is verified round-trip survival (automated fidelity proxy pending human audit).
> Staleness audit: 50,021 HF rows (50,020 distinct names; 1 duplicate 'aux') in LeanDojo Benchmark 4 subset (Lean v4.2.0-rc4): 18.3% (9,130 rows / 9,129 distinct) gone, 1.5% (742) deprecated, 80.3% (40,149) exist. Full 2023 benchmark name list vs. 264,717 public non-deprecated theorems in Mathlib v4.35.0: 80,469 (30.4%) overlap, 184,248 (69.6%) unseen.
> Sources: https://github.com/brando90/lean4ai/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md, https://github.com/brando90/lean4ai/blob/main/experiments/RESULTS.md.

## Slide 14

- Result 3 (boundary): CS 197 exploratory runs, withheld 2024 AWS
- tables, and requirements for a controlled study

- BACKUP · 4/5

- CS 197 = Stanford Computer Science 197; AWS = Amazon Web Services; no DT = no differential testing. Internal AWS scores omitted.

- Bottom line: Neither historical CS 197 runs nor confounded withheld 2024 evaluations isolate a Lean-to-natural-language benefit.

- Sources: latex_paper/lean2agi_tmlr_2026/sections/experiments.tex & limitations.tex; experiments/lean2agi_tmlr_2026/qa.md (commit 0ca10de).

| Study / Cohort | Corpus & Recipe | Public Observed Result | Boundary / Confound |
| --- | --- | --- | --- |
| CS 197 Writeup A (Jadhav et al.) | Mistral (251k tokens) / Claude (101k) | Category MATH tables (in-repo) | 6–26 tasks/category; unreliable |
| CS 197 Writeup B (Mlauzi et al.) | AI4M/leandojo-informalized, QLoRA | MATH 15.2%->18.3% vs 10.4% formal (benchmark score) | Prelim.; MMLU college math 38%->41% vs 34% (benchmark score) |
| 2024 AWS open models (withheld) | Qwen2-1.5B, Llama 3.1 8B, etc. | Omitted pending written approval | No no-Lean control; recipes missing |
| 2024 Proprietary 8B (withheld) | Two training setups | Omitted pending written approval | No control omitting Lean data |

- Terms & toolchain boundaries

- Claude terms constraint: 3 private corpora used Claude outputs (banned on Amazon models 01-09-2025); terms check needed before release/training.
- Separate projects excluded: Unrelated theorem-generation work and the unstarted Pantograph supervised fine-tuning (SFT, 0 runs) study stay outside this report.

- Planned design for next controlled run (not yet run)

- Three matched conditions: Untouched base vs. round-trip-filtered Lean informalizations vs. matched-size natural-language math control (QLoRA = Quantized Low-Rank Adaptation).
- Reproducibility pins: Public non-Claude corpus (AI4M or Mathlib v4.35.0), recorded hyperparameters, >= 2 seeds (MMLU = Massive Multitask Language Understanding).

> **Speaker notes:** Backup 4/5 — Boundary & Controls (standalone).
> Clearly separates:
> - CS 197 Writeup A (latex_paper/lean4agi_cs197/, Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda last): Gemma-7B, Mistral-7B, GPT-3.5; 250,991 Mistral tokens + 101,256 Claude tokens; small 6-26 task category groups.
> - CS 197 Writeup B (06-14-2024 PDF, Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh): Llama 3 8B QLoRA on AI4M/leandojo-informalized; MATH 15.2% -> 18.3% (10.4% formal), MMLU college math 38% -> 41% (34% formal), labeled preliminary. Never merge with withheld internship QLoRA numbers.
> - 2024 AWS internship evaluations (Qwen2-1.5B, Llama 3.1 8B, InternLM2.5-1.8B, DeepSeek-Coder-7B, proprietary 8B): omitted pending written approval from Soonho Kong and Zhizhen Qin.
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf, https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/qa.md.

## Slide 15

- Related work & novelty: prior Lean work targets proving;
- we test NL math transfer and add a Lean-checked fidelity filter

- BACKUP · 5/5

- Four literature streams from Section 2 (Related work), verified against references.bib. NL = natural language; SFT = supervised fine-tuning.

- Sources: latex_paper/lean2agi_tmlr_2026/sections/related_work.tex, introduction.tex, and references.bib (commit 0ca10de). CI = confidence interval; no DT = no differential testing.

| Stream | Prior work (verified citations from references.bib) | What is new in this paper |
| --- | --- | --- |
| Formal libraries & provers | Lean 4 (de Moura & Ullrich 2021); Mathlib (mathlib Community 2019); LeanDojo (Yang et al. 2023); MiniF2F (Zheng et al. 2022); ProofNet (Azerbayev et al. 2023); PutnamBench (Tsoukalas et al. 2024); Lean Workbook (Ying et al. 2024); DeepSeek-Prover (Xin et al. 2024) | Reverses direction: instead of using NL to help Lean proving, asks whether informalized Lean proofs improve NL math benchmarks |
| NL assisting Lean & autoformalization | Lean-STaR (Lin et al. 2024); Draft, Sketch, and Prove (DSP; Jiang et al. 2023); Autoformalization (Wu et al. 2022); Herald (Gao et al. 2024); data quality & selection (Lu et al. 2024; Chan et al. 2025; Obbad et al. 2024); Back-translation (Sennrich et al. 2016) | Shows compile-only pass@k accepts 94.5% of mismatched ProofNet statements; adds blind re-formalization + Lean equivalence filter |
| NL math pretraining & SFT corpora | OpenWebMath (Paster et al. 2024); Llemma (Azerbayev et al. 2024); DeepSeekMath (Shao et al. 2024); MetaMath (Yu et al. 2024); MAmmoTH (Yue et al. 2024); Textbooks (Gunasekar et al. 2023) | Explains why narrow informalized corpora and unrecorded 2024 recipes prevent isolating data effects without matched no-Lean controls |
| Narrow SFT & low-rank limits | Catastrophic forgetting (Kirkpatrick et al. 2017); Low-Rank Adaptation (LoRA; Hu et al. 2022); Quantized LoRA (QLoRA; Dettmers et al. 2023) | Audits unrecorded 2024 recipes, missing no-Lean controls, and 18.3% Mathlib theorem-name staleness since 2023 |

- Strictly new contributions (Introduction, Section 1)

- (1) Honest public separation of verified 2026 Lean-checked measurements from confounded, withheld 2024 evaluations;  (2) Lean-checked compile-versus-faithful proof that ProofNet compile pass@100 (0.967–0.995) does not measure translation fidelity (94.5% mismatched compile);  (3) Lean-checked round-trip fidelity filter on 200 modern Mathlib v4.35.0 declarations (167/200 = 83.5%, 95% Wilson CI [77.7%, 88.0%], no DT) plus 2023-vs-v4.35.0 staleness audit.

> **Speaker notes:** Backup 5/5 — Related Work & Novelty (citations verified word-for-word against latex_paper/lean2agi_tmlr_2026/references.bib, commit 0ca10de).
> Verified bibliography entries cited on slide (ACL = Association for Computational Linguistics; ICLR = International Conference on Learning Representations; NeurIPS = Conference on Neural Information Processing Systems; NeurIPS D&B = NeurIPS Datasets and Benchmarks; NMT = Neural Machine Translation):
> - de Moura & Ullrich (2021): The Lean 4 theorem prover and programming language (demoura2021lean4).
> - The mathlib Community (2019): The Lean mathematical library, arXiv:1910.09336 (mathlib2020).
> - Yang et al. (2023): LeanDojo: Theorem Proving with Retrieval-Augmented Language Models, NeurIPS D&B (yang2023leandojo).
> - Zheng et al. (2022): MiniF2F, ICLR (zheng2022minif2f).
> - Azerbayev et al. (2023): ProofNet, arXiv:2302.12433 (azerbayev2023proofnet).
> - Tsoukalas et al. (2024): PutnamBench, NeurIPS D&B (tsoukalas2024putnambench).
> - Ying et al. (2024): Lean Workbook, NeurIPS D&B (ying2024leanworkbook).
> - Xin et al. (2024): DeepSeek-Prover, arXiv:2405.14333 (xin2024deepseekprover).
> - Lin et al. (2024): Lean-STaR, arXiv:2407.10040 (lin2024leanstar).
> - Jiang et al. (2023): Draft, Sketch, and Prove (DSP), ICLR (jiang2023dsp).
> - Wu et al. (2022): Autoformalization with Large Language Models, NeurIPS (wu2022autoformalization).
> - Gao et al. (2024): Herald, arXiv:2410.10878 (gao2024herald).
> - Lu et al. (2024): Process-driven autoformalization (lu2024processdriven).
> - Chan et al. (2025): Lean-ing on Quality, arXiv:2502.15795 (chan2025leaning).
> - Obbad et al. (2024): ZIP-FIT, arXiv:2410.18194 (obbad2024zipfit).
> - Sennrich et al. (2016): Improving NMT Models with Monolingual Data, ACL (sennrich2016backtranslation).
> - Paster et al. (2024): OpenWebMath, ICLR (paster2024openwebmath).
> - Azerbayev et al. (2024): Llemma, ICLR (azerbayev2024llemma).
> - Shao et al. (2024): DeepSeekMath, arXiv:2402.03300 (shao2024deepseekmath).
> - Yu et al. (2024): MetaMath, ICLR (yu2024metamath).
> - Yue et al. (2024): MAmmoTH, ICLR (yue2024mammoth).
> - Gunasekar et al. (2023): Textbooks Are All You Need (gunasekar2023textbooks).
> - Kirkpatrick et al. (2017): Overcoming catastrophic forgetting (kirkpatrick2017ewc).
> - Hu et al. (2022): LoRA, ICLR (hu2022lora).
> - Dettmers et al. (2023): QLoRA, NeurIPS (dettmers2023qlora).
> Sources: https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/sections/related_work.tex, references.bib.
