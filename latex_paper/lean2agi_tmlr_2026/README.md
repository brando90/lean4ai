# Joint Lean-to-natural-language paper (public LaTeX, 11-29-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/README.md>

**Date:** 11-29-2026

**TLDR:** Public LaTeX for the joint paper lives here. Brando Miranda is first author. Soonho Kong and Zhizhen Qin (Amazon Web Services) are the confirmed co-authors. The 2024 AWS scores, including Model P (Olympus), are placeholders until they approve release. Build with `make` from this directory.

Working title: “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”.

## Build

From this directory:

```bash
make
```

That runs `latexmk -pdf`. The PDF is `main.pdf` and is gitignored. `make clean` removes the build files.

Requirements: `pdflatex`, `bibtex`, and `latexmk`. The class is the standard `article` class, matching `latex_paper/lean4agi_cs197/`. The TMLR (Transactions on Machine Learning Research) style files stay in `experiments/lean2agi_tmlr_2026/paper/` for the later TMLR formatting. This source is the Stanford Library draft.

## What is in the source

- `main.tex` sets the author block.
- `sections/` holds the abstract, introduction, related work, method and fidelity filter, experiments and results, limitations, and conclusion.
- `references.bib` is the bibliography already checked in `experiments/lean2agi_tmlr_2026/paper/refs.bib`.
- `figures/fig_roundtrip.pdf` is the public 200-statement round-trip figure.

## What is not in the source

The 2024 internship accuracies, standard errors, and Model P curves. Table `tab:heldback` names those runs and leaves the cells empty of scores. Decisions: `experiments/lean2agi_tmlr_2026/qa.md`.

## Publication

Stanford Library (Stanford Digital Repository technical report) once the pending authors and any approved tables are settled. TMLR only after that deposit. Not submitted.

## Still open

- Joseph Rotella (Northeastern University) and Leonardo de Moura are commented as pending in `main.tex`. They are not on the author block.
- CS 197 student authorship versus acknowledgment is commented and undecided.
- Soonho Kong and Zhizhen Qin have no confirmed paper email in this file.
- Stanford Library deposit is not done.
