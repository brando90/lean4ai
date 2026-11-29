# Joint Lean-to-natural-language paper: decisions and draft folder (11-27-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/README.md>

**Date:** 11-27-2026

**Google companion (Q&A):** <https://docs.google.com/document/d/1yAL2f4eUFf_W4x7JC_JY1e7RnF7QosHayMbraZ-F3F4/edit>

**TLDR:** Brando Miranda is first author of the joint Lean-to-natural-language paper. Soonho Kong (AWS) and Zhizhen Qin (AWS) are confirmed. Joseph Rotella and Leonardo de Moura are pending. Both this paper and the CS 197 paper go to the Stanford Library once ready; the final joint paper then goes to TMLR (Transactions on Machine Learning Research). Amazon scores stay out of this public folder.

Working title: “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”.

Status: draft, not submitted. As of 11-29-2026 the public LaTeX, with 2024 scores omitted, is `latex_paper/lean2agi_tmlr_2026/`. The private draft PDF still holds the unapproved tables and is not in git.

Repo workflow (Brando Miranda, 11-27-2026): this experiment folder lives on `main`. New lean4ai work goes in an experiment folder on `main`, which he prefers over a feature branch. Push directly to `main` unless the host cannot, in which case the pull request targets `main` and the report says so.

## Goal

Test whether training on informalized Lean 4 proofs improves natural-language math, and whether a Lean-checked fidelity filter can say which informalizations are faithful. The decision this folder records (Brando Miranda, 11-27-2026) is the author split and the publication order, not a new training run.

## Structure

```
experiments/lean2agi_tmlr_2026/
├── README.md
├── mega_prompt.md          # paste-ready agent prompt, public-safe
├── qa.md                   # decisions and remaining questions
└── paper/
    ├── refs.bib
    ├── tmlr.sty
    ├── tmlr.bst
    ├── fancyhdr.sty
    ├── math_commands.tex
    └── fig_roundtrip.pdf   # Lean-checked round trip, 167/200
```

The CS 197 paper lives at `latex_paper/lean4agi_cs197/`, not in this folder.

## Authorship (11-27-2026)

Confirmed author block for the joint paper, in this order:

1. Brando Miranda — first author
2. Soonho Kong — AWS (Amazon Web Services)
3. Zhizhen Qin — AWS

Pending. Do not put them on a submitted author list until they confirm:

- Joseph Rotella, Northeastern University (Soonho Kong, 11-02-2026: ask him)
- Leonardo de Moura (invited by Brando Miranda on 11-02-2026; no reply was found in the mailboxes searched for the 11-26-2026 source note)

AWS credit: Soonho Kong said it is enough that he and Zhizhen Qin are co-authors. Do not invent a separate AWS acknowledgment sentence.

The CS 197 paper has a different author block: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, and Brando Miranda as senior (last) author. Whether those students, or the June 2024 team (Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh), are also authors of this joint paper is still open.

## Publication pipeline (11-27-2026)

1. CS 197 paper (`latex_paper/lean4agi_cs197/`): Stanford Library (Stanford Digital Repository technical report) once ready.
2. This joint paper: Stanford Library technical report once written.
3. After that deposit, the final joint paper goes to TMLR.

The Pantograph supervised-fine-tuning plan in `experiments/pantograph_sft_scaling_2026/` is a separate study. Synthetic Theorem Generation in Lean (the TII / Technology Innovation Institute paper) stays out of this folder.

## What Soonho already sent

On 11-01-2026 Soonho Kong emailed `BrandoInternship2024.zip` (also on Google Drive). Brando Miranda clarified on 11-27-2026 that this “data” means the tables, plots, figures, and evaluation results in that zip, not a raw generated training corpus. Do not expect another corpus delivery from Soonho Kong. Do not copy Amazon-internal scores, including Model P (Olympus), into this public tree. Public 2026 numbers stay in `experiments/RESULTS.md`.

## What is in `paper/`

- `paper/refs.bib`: bibliography checked against arXiv titles and authors.
- `paper/tmlr.sty`, `tmlr.bst`, `fancyhdr.sty`, `math_commands.tex`: TMLR template files, kept for the eventual TMLR version.
- `paper/fig_roundtrip.pdf`: Lean-checked round-trip outcomes for 200 pairs (167 survive). Code: `experiments/lean_to_nl_modern_pilot_2026/` on `main` (copied from `exp/lean-to-nl-modern-pilot` at `bcce657` on 11-29-2026).

As of 11-29-2026 the public prose is `latex_paper/lean2agi_tmlr_2026/`. Internship score tables and analysis scripts that contain those scores stay private until Soonho Kong and Zhizhen Qin approve release.

## Method

1. Read `qa.md` before editing the draft or the author block.
2. Use `mega_prompt.md` for a later agent session. It does not authorize a training run by itself.
3. Keep every public number labeled Lean-checked, benchmark score, or reading. Compile success is not translation fidelity.
4. Deposit at the Stanford Library before a TMLR submission. Do not submit in this task.

## Dependencies

- Public results file: `experiments/RESULTS.md`.
- CS 197 source: `latex_paper/lean4agi_cs197/`.
- Private tables (not in git): the 11-01-2026 zip and the private consolidated Google Doc named in `qa.md`.
- No API key is required to read this folder.

## Status

| Step | Status | Notes |
|------|--------|-------|
| Author split recorded | Done | 11-27-2026, this README and `qa.md` |
| Stanford Library then TMLR order recorded | Done | Both papers to the Library; joint paper then to TMLR |
| “Data” means zip tables, not a raw corpus | Done | 11-27-2026 clarification |
| Internship scores kept out of git | Done | Still true in `experiments/RESULTS.md` |
| Joseph Rotella and Leonardo de Moura | TODO | Ask; do not list them yet |
| Stanford Library deposit | TODO | After each paper is written |
| TMLR submission of the joint paper | TODO | Only after the Library deposit and collaborator approval |
| Public LaTeX with scores omitted | Done | `latex_paper/lean2agi_tmlr_2026/`, 11-29-2026 |
| Score-bearing draft in `paper/` | Blocked | Waiting on Soonho Kong and Zhizhen Qin |
