# CLAUDE.md — lean4ai

Read `~/agents-config/INDEX_RULES.md` for all global rules, machine docs, and workflow routing.

**Remote fallback:** If `~/agents-config/` is not available locally, fetch files from `https://raw.githubusercontent.com/brando90/agents-config/main/`.

---

## Automatic Claude and Codex jobs (Brando, 11-03-2026)

Applies to every job that calls Claude or Codex without a person typing each turn: cron, launchd, queues, loops, supervisors, watchers, tmux, headless. Full rule: [automation rules](https://github.com/brando90/agents-config/blob/main/rules/automation.md); job list: [manifest](https://github.com/brando90/agents-config/blob/main/automation/manifest.md).

- **Transcript log:** a full transcript goes to a log path chosen before the job starts. No `--no-session-persistence`, `--ephemeral` or equivalent. A job with no log path does not start.
- **End condition:** a time limit, item count or stop file; nothing loops forever.
- **Manifest:** the job is listed (what it does, account, schedule, log path, stop command, stop-email) before its first start.
- **Ceiling:** queue gates stop at 80% of the weekly limit, all-model and Fable meters.
- **Stop email:** when a job that was looping stops, it emails brando.science@gmail.com and brandojazz@gmail.com: what it was doing, why it stopped, suggested next steps (even "done, ignore").
- **No restart** of a stopped job without Brando's yes. Background jobs default to Sonnet 5.5 at medium effort; Opus or Fable at max only with his yes per job.

## Project

Research repo for "Can Lean4 (and thus Formal Methods) Improve Language Models?" — Pantograph-based SFT scaling study targeting TMLR/NeurIPS 2026.

## Stack

- Python 3.10+, PyTorch, HuggingFace (transformers, peft, trl, datasets)
- Lean 4 + Pantograph (PyPantograph)
- vLLM for inference, lm_eval for benchmarks
- SNAP cluster (Stanford): A100 80GB — see `~/agents-config/machine/snap.md`

## Structure

- `src/lean4agi/` — original CS197 paper code (formal→informal, fine-tuning)
- `experiments/pantograph_sft_scaling_2026/` — current experiment plan (00–13 subfolders with Claude Code dispatch prompts)
- `latex_paper/lean4agi_cs197/` — original CS197 paper LaTeX (section-split)
- `latex_paper/lean2agi_tmlr_2026/` — active public-safe joint paper LaTeX (`main.tex` Stanford Library, `00_main_tmlr_2026.tex` double-blind TMLR, `00_main_arxiv.tex` preprint + supplementary; compiled PDFs committed beside sources)
- `slides/lean2agi_phd_defense_style/` — 15-slide deck (10 Stanford PhD-defense-style main slides + 5 executive backup summary slides: `lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx`, `.pptx.pdf`, `.pptx.md`, 4 charts, `generate_charts.py`, `build_deck.py`)
- The Lean-ing on Quality paper (arXiv 2502.15795: backtranslation, training, dataset generation, `src/lean4math`) moved to https://github.com/brando90/agi4lean on 2026-11-01. The old tree is kept at tag/branch `archive/pre-agi4lean-split-2026-11-01`.

## Commands

```bash
pip install -e ~/lean4ai          # install in editable mode
conda activate lean4ai            # activate env
```

## Project-specific rules

These supplement the global rules in `~/agents-config/INDEX_RULES.md`:

- **SNAP cluster paths:** Use `/lfs/<hostname>/0/$USER/` for data, runs, results. Model cache at `$HF_HOME`. See `~/agents-config/machine/snap.md` for full filesystem layout.
- **Typed Python:** Use type hints. No docstrings on every function. Keep code lean.
- **No hardcoded paths** in scripts — always CLI args or env vars.
- **Experiment structure:** Follow `~/agents-config/workflows/expts-and-results.md`. Each experiment subfolder gets a `claude_code.md` prompt.
- **Experiment folders on `main`:** For `brando90/lean4ai`, new work lives in an experiment folder on `main`. Brando prefers that over both feature branches and GitHub issues, as on his other projects (agents-config Trigger Rule 81; Brando, 11-27-2026 and 11-29-2026). Track leftovers in `experiments/ISSUES.md`. Push finished work directly to `main`. A host that cannot push to `main` opens a pull request against `main` and says so. Never force-push `main`. Do not delete `archive/pre-agi4lean-split-2026-11-01` (tag or branch).

## Papers (Brando, 11-27-2026)

Two informalization papers. Do not merge the Synthetic Theorem Generation paper (Technology Innovation Institute, TII) into either.

- **CS 197 paper** (`latex_paper/lean4agi_cs197/`, title “Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration”): Brando Miranda is the senior (last) author. Stanford Library (Stanford Digital Repository technical report) once the writeup is ready.
- **Joint Lean-to-natural-language paper** (`latex_paper/lean2agi_tmlr_2026/`, decisions in `experiments/lean2agi_tmlr_2026/`; working title “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”): Brando Miranda is the first author. Soonho Kong (Amazon Web Services, AWS) and Zhizhen Qin (AWS) are confirmed co-authors. Joseph Rotella (Northeastern University) and Leonardo de Moura are pending and stay off the author block until they confirm. Stanford Library technical report once written, then the final version to TMLR (Transactions on Machine Learning Research). Prompt and decisions: `experiments/lean2agi_tmlr_2026/mega_prompt.md` and `experiments/lean2agi_tmlr_2026/qa.md`.
- Amazon-internal scores, including Model P (Olympus, the Amazon 8B model), stay out of this public repo until Soonho Kong and Zhizhen Qin approve. The zip Soonho Kong sent on 11-01-2026 is tables, plots, figures, and evaluation results, not a raw training corpus.

## Conventions

- Experiment subfolders: `00_name`, `01_name`, etc.
- Seeds: 42, 43, 44
- JSON targets for all training data
- SLURM job naming: `{phase}_{scale}_{condition}_{seed}`
- W&B entity: `brando-su`, project: `lean4ai-pantograph-sft`

## Old keys

- Old keys that are revoked or outdated, found in the history or in files, are fine to ignore. Do not raise them as a problem or complaint.
- Never print a key.
