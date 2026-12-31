# Can Lean4 (and thus Formal Methods) Improve Language Models (LMs)?

**Active Joint Paper:** *"Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter"* ([`00_main_tmlr_2026.pdf`](latex_paper/lean2agi_tmlr_2026/00_main_tmlr_2026.pdf) double-blind TMLR | [`main.pdf`](latex_paper/lean2agi_tmlr_2026/main.pdf) Stanford Library | [`00_main_arxiv.pdf`](latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf) preprint + supplement)

[Experiment 16](experiments/16_matched_schedule_prefix_start_30Dec2026/PREREG.md) tests whether the math transfer tradeoff persists when the two checkpoints share a learning-rate schedule.

## Submission assessment as of 12-30-2026

**Transactions on Machine Learning Research (TMLR).** The results support submission as a bounded negative-transfer study after a manuscript and release review. Unfiltered Lean trails math and base on MATH-500 even after the overlap screen. The evidence does not establish general harm from Lean, a benefit from statement filtering or equivalence between fillers. Keep the unapproved industry scores out.

**International Conference on Machine Learning (ICML) 2027.** I would hold the main-track submission. The 167-pair pilot confounds repetition and schedule, checks statements only and trades accuracy between tasks. The second model has a severe MATH-500 answer-format problem. **Award assessment.** No. A broadly validated explanation or demonstrated improvement is still missing.

[Experiment 14](experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) tests whether the mixture gap is specific to Lean. [Experiment 15](experiments/15_paired_item_sensitivity_start_30Dec2026/results.md) tests whether observed transfer differences persist when benchmark questions vary. [Combined technical report](latex_paper/mega_tech_report/mega_tech_report.pdf).

## Ranked Experiment-Impact Guide (highest impact first, 12-30-2026)

Scores are benchmark accuracy unless labeled Lean-checked or reading. Differences are percentage points (pp). NL means natural language. The new controls qualify the earlier mixture and duration claims.

| Rank | Experiment / Folder | Recommended Placement | Key Verified Result & Denominators | 1–2 Sentence Rationale |
|---:|:---|:---|:---|:---|
| **1** | [`04_h1_format_controlled_seed_replication_start_13Dec2026/`](experiments/04_h1_format_controlled_seed_replication_start_13Dec2026/) | **Main Body (Table 2, Fig. 2–3, Core Headline)** | `Qwen3-4B-Base` 2M instructed-boxed (`3` seeds, MATH-500 `n=500`, GSM8K `n=1,319`): Lean `-15.40 pp` vs NL (`t=-50.41, p=0.00039`), `-6.20 pp` vs base (`p=0.00035`); format UB holds `3/3` seeds (**H1 refuted**). | Primary preregistered causal centerpiece proving unfiltered informalized Lean harms MATH-500 beyond answer-extraction artifacts on all 3 seeds. |
| **2** | [`14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/`](experiments/14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results.md) | **Main text, after Exp 13** | 9/9 cells, 3 seeds. MATH-500 (500) Lean vs Wikipedia 58.07% vs 57.87%. Shorter training on 167 pairs gained 9.80 pp but cost 7.15 pp on GSM8K (1,319). | The filler comparison weakens a Lean-specific explanation. The duration tradeoff changes how we interpret the filtered pilot. |
| **3** | [`11_cross_family_llama3_replication_start_26Dec2026/`](experiments/11_cross_family_llama3_replication_start_26Dec2026/) | **Main Body (Table 2, Fig. 4c)** | `Meta-Llama-3.1-8B` step-matched (`129` updates, `~1.23M` Lean vs `2.00M` NL tokens, **complete `7/7` cells**, `3` seeds): **GSM8K `-15.34 pp` (`p=0.00236`, `0.15%` no-ans, boxed-only `18.5–21.3%` vs `52.9–56.0%`, `+15.74 pp` above base)**; MATH-500 `-16.40 pp` (`p=0.00064`, format-confounded `86.0%` no-ans from `7.0%` base); MMLU Math `+1.42 pp` (`p=0.104`). | Extends controlled evaluation to a second model family (`Meta-Llama-3.1-8B`) across all 3 seeds, showing inferior GSM8K transfer even on boxed-only items alongside severe MATH-500 format collapse. |
| **4** | [`15_paired_item_sensitivity_start_30Dec2026/`](experiments/15_paired_item_sensitivity_start_30Dec2026/results.md) | **Main text and uncertainty appendix** | Six exploratory comparisons. On 435 screened questions, Lean minus math −15.40 pp [−20.31, −10.57] and minus base −6.05 [−11.65, −0.46] after adjustment. | Paired question resampling tests a different source of uncertainty from seed variation. The MATH-500 mixture interval spans zero. |
| **5** | [`lean_to_nl_modern_pilot_2026/`](experiments/lean_to_nl_modern_pilot_2026/) + [`06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/`](experiments/06_roundtrip_filter_stub_and_survivor_audit_start_25Dec2026/) | **Main Body (Sec. 3 & 4.4, Fig. 1)** | **Lean-checked:** `167/200` (`83.5%`, 95% Wilson CI `[77.7%, 88.0%]`) Mathlib `v4.35.0` statements survive (`116` Tier 1, `51` Tier 2); `18.3%` legacy LeanDojo names gone (`69.6%` Mathlib unseen); Exp 06 stub Fisher `p=0.446`; blinded LLM audit (`n=30`) `4/30` (`13.3%`) consensus errors (`kappa=0.67`, all stub-exposed). | Supplies the paper's constructive methodological contribution—a Lean-checked round-trip statement-fidelity filter—paired with an honest audit of its failure modes (`p167`, stub exposure). |
| **6** | [`13_unconfounded_wave2_and_mix_controls_start_28Dec2026/`](experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/) | **Main Body (Table 2, Fig. 4a–b)** | **DONE (`9/9` cells, `0` mismatches):** **13A** (all `167/167` round-trip-filtered statements + unchecked proofs, exact `30,215` resp tok, `60` steps / `~11.5` ep): `nlprompt` (`44.47%`) vs `idprompt` (`46.60%`) = `-2.13 pp` (`p=0.396`, ns; **`-10.33 pp` vs base, `p=0.00216`**; `-22.73 pp` vs exploratory unmatched Exp 12 NL, Welch `p=0.00018`, UB `3/3`). **13B** (`nl_373k_1epoch` `63.33%`, `770` rows, `25` steps): `mix_63steps - nl_373k_1epoch = -5.27 pp` (paired `p=0.0234`, Welch `p=0.0200`). | Matching all 167 rows removes the apparent prompt advantage. Interpret the mixture comparison alongside Exp 14 because exposure and duration also changed. |
| **7** | [`10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/`](experiments/10_step_matched_mixture_and_lr_sensitivity_start_26Dec2026/) | **Main Body (Table 2, Fig. 4a)** | `Qwen3-4B-Base` (`3` seeds): `mix_63steps - nl_1M = -10.20 pp` (`p=0.00013`, unequal NL dosage); `nl_1M_170steps - nl_1M = -4.20 pp` (`p=0.0261`, leaving `170`-step contrast inconclusive `p=0.326`); **`lr=5e-6` (`124` steps) `-13.60 pp` MATH-500 (`p=0.0099`) and `-9.48 pp` GSM8K (`p=0.0010`)**. | Rules out learning-rate overfitting (`4×` lower LR preserves `-13.60 pp` deficit) and documents both 63-step mixture harm and multi-epoch NL degradation. |
| **8** | [`08_step_matched_and_llama3_replication_start_26Dec2026/`](experiments/08_step_matched_and_llama3_replication_start_26Dec2026/) | **Main Body (Table 2, Fig. 2–3)** | Exp 08a `lean_124steps` (`3` seeds, capped at `nl_2M`'s `124` updates): MATH-500 `-16.00 pp` vs `nl_2M` (`p=0.00021`), `-6.80 pp` vs base (`p=0.00029`), `-0.60 pp` vs `lean_2M` (`p=0.095`). | Core robustness control ruling out optimizer-update mismatch (`211` vs `124` steps) on the pure Lean arm with near-zero seed variance (`t = -69.28`). |
| **9** | [`05_stage2_mixture_clean_and_mmlu_start_25Dec2026/`](experiments/05_stage2_mixture_clean_and_mmlu_start_25Dec2026/) (`Exp 05b` 8M + `Exp 05` Stage 2) | **Main Body (Table 2, Fig. 2–3)** | **Exp 05b (8M instructed, Sherlock L40S, `3` seeds):** MATH-500 `-15.73 pp` (`p=0.0014`, `-5.53 pp` vs base, format UB `3/3`), MMLU Math `-1.21 pp` vs NL / `-2.27 pp` vs base (`p=0.018`). **Exp 05 (2M):** `lean_clean_2M` `-16.13 pp` (`p=0.0102`); `mix_2M - nl_1M` `-6.67 pp` (`p=0.0321`, inconclusive at `0.025`). | Proves the `-15 pp` substantive MATH-500 deficit persists unchanged at `4×` scale (`8M` tokens) and that naive regex syntax cleaning fails (`-16.13 pp`). |
| **10** | [`12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/`](experiments/12_wave2_pilot_filtered_vs_unfiltered_sft_start_26Dec2026/) | **Core Appendix (context for Exp 13A; Fig. 4b)** | `Qwen3-4B-Base` (`33,303` exact total tokens, `60` steps, `3` seeds): `wave2_filtered_nlprompt` (`72` rows) scored `+10.27 pp` over bare-ID (`167` rows, `p=0.0142`), neutral vs base (`+0.13 pp`), and `-12.27 pp` vs `nl_math_54k` (`p=0.00074`, format UB `3/3`). | Initial total-token-matched Wave 2 pilot whose `+10.27 pp` NL-prompt jump was overturned once Exp 13A matched all `167` survivors on exact response tokens; preserved as methodological context and for its `nl_math_54k` reference. |
| **11** | [`qwen3_repro_2026_11_01/`](experiments/qwen3_repro_2026_11_01/) | **Main Body (Sec. 4.4, Table 1) + Core Appendix A.2** | **Lean-checked:** `Qwen3-1.7B/4B/8B-Base` on `183` ProofNet-v3 test tasks (`N=100`, Lean `4.15`): `pass@100 = 0.967 / 0.989 / 0.995` (`183/183` gold compile), paired with `94.5%` mismatched-task compile rate (`brando90/agi4lean`). | Anchors the paper's "compile ≠ faithful" thesis with clean, re-verified `pass@k` controls and documents the retracted batched-checker bug transparently. |
| **12** | [`03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/`](experiments/03_lean_sft_harm_training_data_diagnosis_start_02Dec2026/) | **Main Body (Sec. 4.4 prose) + Core Appendix** | Training-data audit (`n=200` Codex + `n=50` Claude, `kappa=0.74–1.00`): `100%` bare-ID Lean prompts, `0.65%` vs `93.5%` answer markers, `95.5%` general proofs vs `85.5%` computational problems, `66.0%` vs `37.5%` errors; boxed instruction recovers `55.2%` of MATH-500 gap (`-33.0 -> -14.8 pp`, seed 42). | Explains *why* legacy LeanDojo harms computational math (bare-ID prompts, proof-vs-computation mismatch, and high hallucination rate) and motivated Exp 04 and Exp 12. |
| **13** | [`07_mechanism_analysis_and_icml_qa_start_26Dec2026/`](experiments/07_mechanism_analysis_and_icml_qa_start_26Dec2026/) | **Main Body (Fig. 3b) + Core Appendix** | Exploratory CPU diagnostics on Exp 04: `lean_2M` loses to `nl_2M` on `7/7` MATH-500 subjects, forgets `73.3` base-correct items/seed (`75.5%` extractable wrong boxed answers), compresses length `-13.6%` vs base (`-17.2%` vs NL). | Provides crisp visual and mechanistic evidence (Fig. 3b) showing the harm is broad cross-subject forgetting rather than isolated tactic leaks. |
| **14** | [`01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/`](experiments/01_controlled_informalized_lean_sft_qwen3_start_29Nov2026/) | **Main Body (Table 2, Fig. 3a — Baseline)** | `Qwen3-4B-Base` 8M original prompt (`3` seeds): MATH-500 `-36.20 pp` (`p=0.00027`), GSM8K `-10.69 pp` (`p=0.0071`); **H1 not supported**. | Establishes the initial 8M preregistered failure and motivates the format-vs-substance decomposition in Exp 02–04. |
| **15** | [`02_exp01_prediction_diagnostics_start_01Dec2026/`](experiments/02_exp01_prediction_diagnostics_start_01Dec2026/) + [`09_mix_step_context_and_format_analysis_start_26Dec2026/`](experiments/09_mix_step_context_and_format_analysis_start_26Dec2026/) | **Core Appendix / Supplementary** | Exp 02 (`12,733` rows): `46.6%` vs `5.3%` unextracted MATH-500 in Exp 01 (`joint_format_and_substantive`). Exp 09: `mix_2M` keeps `94.8%` boxing; `nl_1M` beats `nl_2M` by `+4.27 pp` (`p=0.0039`). | Useful exploratory CPU diagnostics that rule out simple extraction explanations for Exp 01 and Exp 05 mixtures; secondary to causal GPU runs. |
| **16** | [`lean2agi_tmlr_2026/`](experiments/lean2agi_tmlr_2026/) | **Governance / Internal Only (Not Paper Results)** | Governance decisions (`qa.md`, `mega_prompt.md`, `HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md`). | Records author/privacy boundaries (withheld 2024 AWS scores, pending co-authors); never cited as empirical data. |
| **17** | [`pantograph_sft_scaling_2026/`](experiments/pantograph_sft_scaling_2026/), [`march/`](experiments/march/), [`pass_at_k/`](experiments/pass_at_k/) | **Excluded / Future Work / Historical Archive** | `0` completed runs in `pantograph_sft_scaling_2026/`; historical scripts/logs in `march/` and `pass_at_k/`. | Unstarted separate scaling roadmap and legacy logs; keep explicitly excluded from manuscript claims. |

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
