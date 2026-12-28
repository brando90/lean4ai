# AGENTS.md / CLAUDE.md — lean4ai

Read `~/agents-config/INDEX_RULES.md` for all global rules, machine docs, and workflow routing.

**Remote fallback:** If `~/agents-config/` is not available locally, fetch files from `https://raw.githubusercontent.com/brando90/agents-config/main/`.

---

## Experiment folders on `main` (preferred over branches and GitHub issues)

For `brando90/lean4ai`, put new work in an experiment folder under `experiments/` on `main`. Brando Miranda prefers experiment folders on `main` over both feature branches, pull requests, and GitHub issues, matching his other projects (`11-27-2026`, `11-29-2026`).

- **Merge to `main` by default:** Commit with explicit pathspecs (`git add -- <files>`, never `git add -A`) and push finished work directly to `origin/main` (`agents-config` Trigger Rule 81). A host unable to push to `main` opens a pull request against `main` and says so.
- **No feature branches or GitHub issues:** Track leftover items and archived issue notes in [`experiments/ISSUES.md`](experiments/ISSUES.md), and register new experiments in [`experiments/README.md`](experiments/README.md). If any non-`main` branch exists other than the protected archive branch/tag below, inspect its diff, merge its work cleanly into `main`, push `main`, and delete the merged branch so only `main` + the archive ref remain on `origin`.
- **Protected refs & safety:** Never force-push `main`. Do **not** delete `archive/pre-agi4lean-split-2026-11-01` (tag or branch). Keep `AGENTS.md` and `CLAUDE.md` byte-identical (`cmp -s AGENTS.md CLAUDE.md`).

## Automatic Claude and Codex jobs (Brando, 11-03-2026)

Applies to every job that calls Claude or Codex without a person typing each turn: cron, launchd, queues, loops, supervisors, watchers, tmux, headless. Full rule: [automation rules](https://github.com/brando90/agents-config/blob/main/rules/automation.md); job list: [manifest](https://github.com/brando90/agents-config/blob/main/automation/manifest.md).

- **Transcript log:** a full transcript goes to a log path chosen before the job starts. No `--no-session-persistence`, `--ephemeral` or equivalent. A job with no log path does not start.
- **End condition:** a time limit, item count or stop file; nothing loops forever.
- **Manifest:** the job is listed (what it does, account, schedule, log path, stop command, stop-email) before its first start.
- **Ceiling:** queue gates stop at 80% of the weekly limit, all-model and Fable meters.
- **Stop email:** when a job that was looping stops, it emails brando.science@gmail.com only (no Cc or Bcc; Brando, 12-28-2026): what it was doing, why it stopped, suggested next steps (even "done, ignore").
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
- `experiments/README.md` & `experiments/ISSUES.md` — experiment index and repo tracking (open items, archived PRs, branches, and GitHub issues folded onto `main`)
- `experiments/pantograph_sft_scaling_2026/` — current experiment plan (00–13 subfolders with Claude Code dispatch prompts)
- `experiments/lean2agi_tmlr_2026/` — joint-paper governance (`qa.md`, `mega_prompt.md`, `HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md`)
- `experiments/lean_to_nl_modern_pilot_2026/` — modern Mathlib `v4.35.0` round-trip fidelity pilot & staleness audit
- `experiments/qwen3_repro_2026_11_01/` — ProofNet-v3 `Qwen3-Base` compile reproduction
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
- **Opt-in QA:** Model-reviewer QA (`light qa`, `mid qa`, `mega qa`) is explicit opt-in only per `agents-config` Hard Rule 3.

## Papers (Brando, 11-27-2026)

Two informalization papers. Do not merge unrelated external theorem-generation work into either.

- **CS 197 paper** (`latex_paper/lean4agi_cs197/`, title “Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration”): Brando Miranda is the senior (last) author. Stanford Library (Stanford Digital Repository technical report) once the writeup is ready.
- **Joint Lean-to-natural-language paper** (`latex_paper/lean2agi_tmlr_2026/`, decisions in `experiments/lean2agi_tmlr_2026/`; working title “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”): Brando Miranda is the first author. Soonho Kong (Amazon Web Services, AWS) and Zhizhen Qin (AWS) are confirmed co-authors. Joseph Rotella (Northeastern University) and Leonardo de Moura are pending and stay off the author block until they confirm. Stanford Library technical report once written, then the final version to TMLR (Transactions on Machine Learning Research). Prompt and decisions: `experiments/lean2agi_tmlr_2026/mega_prompt.md` and `experiments/lean2agi_tmlr_2026/qa.md`.
- Amazon-internal scores, including a proprietary 8B model, stay out of this public repo until Soonho Kong and Zhizhen Qin approve. The zip Soonho Kong sent on 11-01-2026 is tables, plots, figures, and evaluation results, not a raw training corpus.

## Conventions

- Experiment subfolders: `00_name`, `01_name`, etc.
- Seeds: 42, 43, 44
- JSON targets for all training data
- SLURM job naming: `{phase}_{scale}_{condition}_{seed}`
- W&B entity: `brando-su`, project: `lean4ai-pantograph-sft`

## Old keys

- Old keys that are revoked or outdated, found in the history or in files, are fine to ignore. Do not raise them as a problem or complaint.
- Never print a key.
