# Can Lean4 (and thus Formal Methods) Improve Language Models (LMs)?

**Active Joint Paper:** *"Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter"* ([`00_main_tmlr_2026.pdf`](latex_paper/lean2agi_tmlr_2026/00_main_tmlr_2026.pdf) double-blind TMLR | [`main.pdf`](latex_paper/lean2agi_tmlr_2026/main.pdf) Stanford Library | [`00_main_arxiv.pdf`](latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf) preprint + supplement)

## Submission assessment as of 12-30-2026

**Transactions on Machine Learning Research (TMLR), 7/10.** The evidence supports a narrowly framed negative-transfer paper after a manuscript and release review. At two million tokens, unfiltered Lean trailed natural-language math by 15.40 points on MATH-500. Two thirds of the gap came from pairs where both answers were extractable. On 167 filtered pairs the same training trajectory produced a tradeoff in all three seeds. At update 11 rather than 60, MATH-500 rose 9.87 points while GSM8K fell 6.62. Missing answers could erase the gain, but cannot account for the loss. The pilot cannot establish that filtering improves reasoning.

**International Conference on Machine Learning (ICML) 2027, 4/10. Hold. Award NO.** These are judgments of evidence readiness, not calibrated acceptance probabilities. The two corpora differ in mathematical domain. The filter checks statements, and training has used just 167 filtered pairs. The second model's 86% missing-answer rate under Lean limits the cross-family evidence on MATH-500.

**#1 blocker experiment.** Test the value of filtering at two million total training tokens per arm, drawn without repetition. Draw filtered and randomly selected examples from one Mathlib source pool and match supervised tokens, example lengths, training updates and seeds. Include an unchanged base and a natural-language math control. Freeze the tasks, answer extraction and multiplicity adjustment before training. I would raise the broader claim only if the adjusted lower bound for filtered minus random exceeds zero on both MATH-500 and GSM8K across three concordant seeds, with a gain over base robust to missing answers. This is a proposed criterion. The current 167 examples contain 71,941 tokens, including 30,215 response tokens, before end tokens.

[Experiment 18](experiments/18_mathlib_filter_token_feasibility_start_31Dec2026/PREREG.md) checks whether Mathlib can supply a fair training comparison to test whether filtering Lean informalizations improves natural-language math reasoning.

[Experiment 19](experiments/19_roundtrip_filter_composition_start_01Jan2027/PREREG.md) checks whether that Lean-checked round-trip filter changes which mathematics survives among the 200 public Mathlib informalizations, a composition threat to interpreting a later filtered-versus-random comparison of natural-language math.

[Experiment 16](experiments/16_matched_schedule_prefix_start_30Dec2026/results.md) finds the tradeoff within each run. Neither schedule comparison at equal exposure was conclusive. [Experiment 17](experiments/17_paired_answer_transitions_start_30Dec2026/results.md) counts answer transitions. See the [combined technical report](latex_paper/mega_tech_report/mega_tech_report.pdf).

## Ranked evidence as of 12-30-2026

Rank reflects relevance to the submission decision. Differences are accuracy percentage points (pp). MATH-500 has 500 questions and GSM8K has 1,319. Unless marked otherwise, intervals are 95% and p-values refer to the original experiment's seed tests. Question intervals condition on fitted models. Each linked commit contains the evidence for its row.

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
|---:|---|---|---|---|
| 1 | [`04_h1_format_controlled_seed_replication_start_13Dec2026/`](experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/) · [`8849d91`](https://github.com/brando90/lean4ai/commit/8849d919f9287d56a075486c09b13b9b2e78e697) | Does the answer instruction account for the deficit? | Qwen3-4B-Base, 2M tokens, 500 questions, 3 seeds. Lean minus math −15.40 pp (p=0.00039), minus base −6.20 (p=0.00035). | Main controlled comparison |
| 2 | [`16_matched_schedule_prefix_start_30Dec2026/`](experiments/16_matched_schedule_prefix_start_30Dec2026/results.md) · [`c9b74a4`](https://github.com/brando90/lean4ai/commit/c9b74a459cdac3afeb0ccef8ce7beeef05f97e77) | Does the tradeoff survive on one learning-rate trajectory? | 9 checkpoints, 16,371 grades. Update 11 minus 60 on 500 and 1,319 questions, respectively. MATH-500 +9.87 pp [+5.27, +14.53], GSM8K −6.62 [−9.15, −4.12]. Adjusted 98.75% question intervals. Both fixed-exposure contrasts inconclusive. | Main stopping-time comparison and reproducibility appendix |
| 3 | [`17_paired_answer_transitions_start_30Dec2026/`](experiments/17_paired_answer_transitions_start_30Dec2026/results.md) · [`182c70a`](https://github.com/brando90/lean4ai/commit/182c70a95d42f9a04226875bbf262d14f5a73864) | Do the gaps involve answers the grader can extract on both sides? | 21,828 grades. On 500 questions, both-answer pairs contributed −10.27 pp [−14.00, −6.53] for Lean vs math and +2.47 [−1.13, +6.13] for 11 vs 60 updates. Adjusted question intervals. | Main comparison and paired accounting appendix |
| 4 | [`15_paired_item_sensitivity_start_30Dec2026/`](experiments/15_paired_item_sensitivity_start_30Dec2026/) · [`8aa2c46`](https://github.com/brando90/lean4ai/commit/8aa2c46684d8c375e5ae3b6fb2b6a196f6afc85e) | Does the screened gap depend on a few questions? | 435/500 retained. Lean minus math −15.40 pp [−20.31, −10.57], minus base −6.05 [−11.65, −0.46]. Adjusted question intervals. | Main sensitivity analysis |
| 5 | [`14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/`](experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/) · [`8aa2c46`](https://github.com/brando90/lean4ai/commit/8aa2c46684d8c375e5ae3b6fb2b6a196f6afc85e) | Does the mixture loss require Lean? | 9/9 runs across 3 seeds. On 500 questions, Lean minus Wikipedia +0.20 pp [−1.75, +2.15], Welch p=0.711. Equivalence untested. | Main filler and overlap controls |
| 6 | [`11_cross_family_llama3_replication_start_26Dec2026/`](experiments/11_cross_family_llama3_replication_start_26Dec2026/) · [`3d52a24`](https://github.com/brando90/lean4ai/commit/3d52a24e53e033993202985cf1434422b84dbde4) | Does the gap extend beyond Qwen? | Llama-3.1-8B, 7/7 cells. On 1,319 GSM8K questions Lean trailed math by 15.34 pp (p=0.00236) but beat base by 15.74. MATH-500 had 86% missing under Lean. | Main cross-family comparison |
| 7 | [`05_stage2_mixture_clean_and_mmlu_start_25Dec2026/`](experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/) · [`cb493a9`](https://github.com/brando90/lean4ai/commit/cb493a9418d8ce788530a50afcd1e1c37ad127d4) | Does more data reverse the 2M finding? | 8M tokens, 500 questions, 3 seeds. Lean minus math −15.73 pp (p=0.0014), minus base −5.53 (p=0.00916). | Main scaling and mixture controls |
| 8 | [`08_step_matched_and_llama3_replication_start_26Dec2026/`](experiments/08_step_matched_and_llama3_replication_start_26Dec2026/) · [`d8278ab`](https://github.com/brando90/lean4ai/commit/d8278ab8ee170fe8570acd242807047bbb4a7b28) | Does update count explain the gap? | 124 updates, 500 questions, 3 seeds. Lean minus math −16.00 pp (p=0.00021). | Main update control |
| 9 | [`10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/`](experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/) · [`61dc35f`](https://github.com/brando90/lean4ai/commit/61dc35f4231ccf4fef6190349171b308b1991607) | Is the learning rate too high? | At a fourfold lower rate, 500 questions and 3 seeds, Lean minus math −13.60 pp (p=0.0099). | Main learning-rate and mixture controls |
| 10 | [`lean_to_nl_modern_pilot_2026/`](experiments/lean_to_nl_modern_pilot_2026/) · [`d7935cb`](https://github.com/brando90/lean4ai/commit/d7935cb333e80cd3e7b90c7a234e3369b795b598) | How many translations pass a statement check? | 167/200 passed on Mathlib v4.35.0, 83.5% [77.7%, 88.0%] (Wilson). Proof text unchecked. | Main filter evaluation |
| 11 | [`06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/`](experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/) · [`928d741`](https://github.com/brando90/lean4ai/commit/928d741c2de4ab9cb271becdf9de8e0f4a471b62) | Can the filter miss semantic errors? | Both model readers flagged errors on 4/30 sampled survivors, 13.3% [5.3%, 29.7%] (Wilson). No human adjudication. | Main audit and appendix |
| 12 | [`13_unconfounded_wave2_and_mix_controls_start_28Dec2026/`](experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/) · [`90b2249`](https://github.com/brando90/lean4ai/commit/90b2249579b1d6ae2c8a4a8e5088890d8cb51d08) | Does better prompting help at matched response exposure? | 167 rows, 30,215 response tokens, 3 seeds, 500 questions. Statement minus identifier −2.13 pp (p=0.396). | Main matched prompt analysis |
| 13 | [`12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/`](experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/) · [`61dc35f`](https://github.com/brando90/lean4ai/commit/61dc35f4231ccf4fef6190349171b308b1991607) | What motivated matching examples and response tokens? | 72 vs 167 rows, 3 seeds, 500 questions. +10.27 pp (p=0.0142) under equal total tokens. Different rows confound the comparison. | Pilot appendix |
| 14 | [`qwen3_repro_2026_11_01/`](experiments/qwen3_repro_2026_11_01/) · [`0d97afc`](https://github.com/brando90/lean4ai/commit/0d97afc157716cfead375b36626f31e8dacbf678) | Does compilation establish fidelity? | 183 ProofNet-v3 tasks, 100 samples each. Compile pass@100 ranged from 0.967 to 0.995 across 3 models. Descriptive. | Main compilation controls |
| 15 | [`03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/`](experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/) · [`ea96c55`](https://github.com/brando90/lean4ai/commit/ea96c55542becb416644ffd4f483cd9877b397db) | How much does answer formatting matter? | 500 questions, seed 42. Adding a boxed-answer instruction narrowed the gap from 33.0 to 14.8 pp. Single seed. | Main diagnosis and appendix |
| 16 | [`07_mechanism_analysis_and_icml_qa_start_26Dec2026/`](experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/) · [`f9f8052`](https://github.com/brando90/lean4ai/commit/f9f805233bde203d8ac9df3fe38b11db8234df73) | Is the loss concentrated in one subject? | Lean trailed math on 7/7 MATH-500 subjects over 3 seeds. Exploratory, no test. | Mechanism appendix |
| 17 | [`01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`](experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/) · [`526cd1f`](https://github.com/brando90/lean4ai/commit/526cd1f7ae86f1c7d7052753aa22ca2de9cb24a4) | What happened under the original prompt? | 8M tokens, 500 questions, 3 seeds. Lean minus math −36.20 pp (p=0.00027). Extraction confounded. | Original-prompt baseline |
| 18 | [`02_exp01_prediction_diagnostics_start_01Dec2026/`](experiments/02_exp01_prediction_diagnostics_start_01Dec2026/) · [`8d1ed85`](https://github.com/brando90/lean4ai/commit/8d1ed856cf1e1b3468d68afd8dd453950ec0f2b8) | Did the original parser find an answer? | 12,733 rows across both tasks. On MATH-500, 46.6% missing under Lean vs 5.3% under math. Descriptive. | Parser appendix |
| 19 | [`09_mix_step_context_and_format_analysis_start_26Dec2026/`](experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/) · [`2eecc6c`](https://github.com/brando90/lean4ai/commit/2eecc6cab10d97fdec27e644ef5ea4ee385e416d) | Could extra math exposure affect the mixture control? | 500 questions, 3 seeds. Math at 1M vs 2M tokens gained 4.27 pp (p=0.0039). Exploratory. | Mixture appendix |

The [experiment index](experiments/README.md) also tracks governance, historical scripts and the unrun Pantograph study. They contribute no benchmark results.

---

## Workflow: Experiment Folders on `main` (Preferred Over Branches and GitHub Issues)

New work in `brando90/lean4ai` lives in experiment folders directly on `main` rather than feature branches, pull requests, or GitHub issues (see [`experiments/README.md`](experiments/README.md), [`experiments/RESULTS.md`](experiments/RESULTS.md), [`experiments/ISSUES.md`](experiments/ISSUES.md), [`AGENTS.md`](AGENTS.md), [`CLAUDE.md`](CLAUDE.md), and [`.cursor/rules/`](.cursor/rules/experiment-folders-on-main.mdc)). Keep `archive/pre-agi4lean-split-2026-11-01` intact (do not delete tag or branch), and keep unapproved `2024` AWS internship scores out of this public repo.

# Installation

## 1. Create & Activate the lean4ai Conda Environment
```bash
cd $HOME
conda create -y -n lean4ai python=3.10
conda activate lean4ai
pip install --upgrade pip
```

## 2. Clone and Install lean4ai
```bash
cd $HOME
# Clone the lean4ai repository and initialize all submodules recursively
git clone -b main git@github.com:brando90/lean4ai.git
pip install -e ~/lean4ai
```
The installation uses `pyproject.toml` for modern Python packaging, which:
- Installs all required dependencies automatically
- Sets up the project in editable mode for development

Now install ZIP-FIT to use pass @ k AF with Lean:
```bash
# Clone the ZIP-FIT repository (SSH) and recursively initialize any submodules
git clone --recurse-submodules git@github.com:stair-lab/ZIP-FIT.git
# Change directory into the newly cloned ZIP-FIT repo
cd ZIP-FIT
# Fetch the latest changes and branches from the remote
git fetch origin
# Show all local and remote branches
git branch -a
# Create and switch to the 'bm_dev' branch, tracking remote 'origin/bm_dev'
git checkout -b bm_dev origin/bm_dev
# Display branch details, including local/remote tracking and commit differences
git branch -vv
# Install ZIP-FIT in editable mode, so local changes are reflected immediately
pip install -e ~/ZIP-FIT

# Verify install
pip list | grep zip_fit
pip list | grep lm_eval
pip list | grep vllm
pip list | grep antlr4
# Expected output:
# zip_fit                           1.0.8         /lfs/ampere8/0/brando9/ZIP-FIT
# lm_eval                           0.4.8
# vllm                              0.6.4.post1
# antlr4-python3-runtime            4.11.0 
```
Now to install the rest of ZIP-FIT follow the instructions here: 

# Appendix

### lean4agi
The Lean-ing on Quality code (`src/lean4math`) now lives in https://github.com/brando90/agi4lean; the old tree is tagged `archive/pre-agi4lean-split-2026-11-01`.

LeanDojo lean4 dataset: https://zenodo.org/records/10114185

Processed lean4 dataset: https://huggingface.co/datasets/akjadhav/leandojo-lean4-formal-informal-strings


## To deinitialize the ZIP-FIT git submodule

```bash
# 1) Change to the repository root
cd ~/lean4ai

# 2) Deinitialize the submodule (removes it from .git/config)
git submodule deinit -f ZIP-FIT

# 3) Remove the submodule from Git's index (this unregisters the submodule)
git rm -f ZIP-FIT

# 4) Remove the actual submodule directory from disk
rm -rf ZIP-FIT/

# 5) Delete leftover metadata for the submodule
rm -rf .git/modules/ZIP-FIT

# 6) Remove the entire .gitmodules file (if ZIP-FIT is your only submodule)
rm -f .gitmodules

# 7) Commit the changes so the repository no longer references the submodule
git commit -am "Completely remove ZIP-FIT submodule"
```
