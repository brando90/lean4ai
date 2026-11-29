# Joint Lean-to-natural-language paper (public LaTeX, 11-29-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/latex_paper/lean2agi_tmlr_2026/README.md>

**Date:** 11-29-2026

**TLDR:** Public, modular LaTeX for the joint Lean-to-natural-language paper lives here with committed PDFs for the Stanford Library draft (`main.pdf`), double-blind TMLR submission (`00_main_tmlr_2026.pdf`), and de-anonymized preprint with supplementary (`00_main_arxiv.pdf`). Brando Miranda is first author; Soonho Kong and Zhizhen Qin (Amazon Web Services) are confirmed co-authors; 2024 AWS scores remain withheld pending written approval.

Working title: “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”.

As of 11-29-2026: upgraded with TMLR style files (`tmlr.sty`, `tmlr.bst`), dual double-blind/preprint builds, core reproducibility appendix, toggleable supplementary section, and committed PDFs built in `_build/`.

## Build

From this directory:

```bash
make all    # builds main.pdf, 00_main_tmlr_2026.pdf, and 00_main_arxiv.pdf
make check  # verifies one-sentence-per-line formatting in sections/*.tex
make clean  # removes _build/
```

Build targets:
- `main.pdf` (`main.tex`): `article`-class Stanford Library (Stanford Digital Repository technical report) draft, de-anonymized, with core appendix and supplementary.
- `00_main_tmlr_2026.pdf` (`00_main_tmlr_2026.tex`): double-blind TMLR (`tmlr.sty`) submission build, authors hidden, core appendix only (`\supplementaryfalse`).
- `00_main_arxiv.pdf` (`00_main_arxiv.tex`): de-anonymized TMLR (`[preprint]{tmlr}`) preprint with core appendix and supplementary (`\supplementarytrue`).

Requirements: `pdflatex` and `bibtex`. Auxiliary files stay in `_build/` (gitignored), and all three compiled PDFs stay committed beside the sources.

## What is in the source

- `main.tex`, `00_main_tmlr_2026.tex`, `00_main_arxiv.tex`: root entry points and author/anonymity switches.
- `sections/`: modular one-sentence-per-line `.tex` files (`abstract.tex`, `introduction.tex`, `related_work.tex`, `method.tex`, `experiments.tex`, `limitations.tex`, `conclusion.tex`, `appendix_reproducibility.tex`, `supplementary.tex`).
- `references.bib`: bibliography checked against arXiv titles and authors.
- `figures/fig_roundtrip.pdf`: public 200-statement Mathlib `v4.35.0` round-trip figure (`167/200` survivors).
- `tmlr.sty`, `tmlr.bst`, `fancyhdr.sty`, `math_commands.tex`: TMLR style assets copied from `experiments/lean2agi_tmlr_2026/paper/`.

## What is not in the source

The 2024 internship accuracies, standard errors, and proprietary 8B model curves. Table `tab:heldback` names those runs and leaves the cells empty of scores until Soonho Kong and Zhizhen Qin approve public release in writing. Decisions: `experiments/lean2agi_tmlr_2026/qa.md`.

## Publication

Stanford Library (Stanford Digital Repository technical report) once the pending authors and any approved tables are settled. TMLR only after that deposit. Not submitted.

## Still open

- Joseph Rotella (Northeastern University) and Leonardo de Moura are commented as pending in `main.tex` and `00_main_tmlr_2026.tex`. They are not on the author block.
- CS 197 student authorship versus acknowledgment is commented and undecided.
- Soonho Kong and Zhizhen Qin have no confirmed paper email in this file.
- Stanford Library deposit is not done.
