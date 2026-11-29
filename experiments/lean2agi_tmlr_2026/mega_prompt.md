# Mega prompt: two Lean-to-natural-language papers (11-27-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/mega_prompt.md>

**Date:** 11-27-2026

**TLDR:** This prompt makes an agent finish the bookkeeping and the honest writeup of whether informalized Lean proofs improve natural-language math, as two papers rather than one merged submission. Success means the CS 197 paper lists Brando Miranda last, the joint paper lists him first with only the confirmed AWS co-authors, both are aimed at the Stanford Library, and the joint paper is aimed at TMLR only after that deposit. The deliverable is repo updates plus a private-safe draft, not a submission and not a training run. New work in `brando90/lean4ai` goes in an experiment folder on `main`, which Brando Miranda prefers over a feature branch. Load-bearing constraint: do not copy Amazon-internal scores, including Model P (Olympus), into the public repo, and do not wait on Soonho Kong for a raw training corpus. The zip he already sent is tables, plots, figures, and evaluation results.

Paste everything below this paragraph into a new agent session. Read `~/agents-config/INDEX_RULES.md` before editing the repo.

---

You are executing a research-and-engineering pass on two already-existing lines of work that share one question and stay two papers.

# Goal

Finish and modernize the project whose research question is:

> Does training on informalized Lean proofs (Lean 4 proofs turned into natural-language problem–solution text) improve LLMs at natural-language math?

The answer in the existing 2024 runs is mostly negative, with important confounds. Do that as two papers:

1. The Stanford CS 197 paper already in `latex_paper/lean4agi_cs197/`. Brando Miranda is the senior (last) author. Once it is ready, it goes to the Stanford Library (Stanford Digital Repository technical report). It does not go to TMLR (Transactions on Machine Learning Research).
2. The joint Lean-to-natural-language paper, working title “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”. Brando Miranda is the first author. This paper may cite the CS 197 experiments and the 2024 AWS internship evaluation. Once it is written, it goes to the Stanford Library. After that deposit, the final version goes to TMLR.

Keep the 2026 Lean-checked fidelity work. Add new experiments only when they close a real hole (controls, recorded recipes, fidelity filtering of the text that was actually used for training, a modern public model) and only after Brando Miranda approves the compute. Do not silently merge Synthetic Theorem Generation in Lean.

# Decisions locked by Brando Miranda on 11-27-2026

1. **Experiment folders on `main`.** In `brando90/lean4ai`, put new work in an experiment folder on `main`. Brando Miranda prefers that over a feature branch (agents-config Trigger Rule 81; restated 11-27-2026). Push directly to `main`. If the host cannot push to `main` and forces a pull-request branch, open that pull request against `main` and say so. Never force-push `main`. Leave the archive tag and branch `archive/pre-agi4lean-split-2026-11-01` alone. The round-trip pilot now lives in `experiments/lean_to_nl_modern_pilot_2026/` on `main` (copied from `exp/lean-to-nl-modern-pilot` at `bcce657` on 11-29-2026). Do not start a new feature branch, and do not open a GitHub issue for new work: put it in an experiment folder or in `experiments/ISSUES.md`.
2. **CS 197 authorship.** Senior (last) author: Brando Miranda. The student authors already in `main.tex` stay: Ameya Jadhav, Shane Mion, Rishi Padmanabhan. Do not add AWS authors to that paper.
3. **Joint-paper authorship.** First author: Brando Miranda. Confirmed co-authors: Soonho Kong (AWS) and Zhizhen Qin (AWS). Joseph Rotella (Northeastern University) and Leonardo de Moura are pending. Leave them off the author block until they confirm. Soonho Kong said AWS credit is the two co-author lines. Do not invent a separate acknowledgment sentence.
4. **Publication order.** Both papers go to the Stanford Library once ready. Only the final joint paper continues to TMLR, and only after the Library deposit.
5. **What “the Amazon data” means.** When Brando Miranda referred to the Amazon data from Soonho Kong, he meant the tables, plots, figures, and evaluation results Soonho Kong already sent in `BrandoInternship2024.zip` on 11-01-2026. He did not mean a raw generated training corpus. Do not ask Soonho Kong for generated training data. Do not block the papers on a corpus that was never in that zip.
6. **Public-repo boundary.** Amazon-internal numbers, including every Model P (Olympus) score, stay out of `brando90/lean4ai` until Soonho Kong and Zhizhen Qin approve them in writing. `experiments/RESULTS.md` already follows this. Do not regress it. The separate TII (Technology Innovation Institute) / Synthetic Theorem Generation paper stays out of scope.

# Non-negotiable source-of-truth constraints

1. Ground every path, URL, dataset size, metric, and claim in a source you actually opened. If a number is missing (especially hyperparameters), say it is missing. Never invent a result or a “likely” score.
2. Label every number as one of: **Lean-checked**, **benchmark score**, or **reading** (a person or a model judged text). Compile success is not translation fidelity unless a round-trip or an equivalence proof says so.
3. Amazon 2024 internship numbers are Amazon-internal until Soonho Kong and Zhizhen Qin approve public release. They stay out of the public lean4ai repo and out of any public draft until that approval is explicit. This includes Model P (Olympus) tables. The public `experiments/RESULTS.md` may name the held-back runs and must not gain their scores.
4. This public prompt intentionally does not repeat internship benchmark scores or private corpus sizes. Read them from the private consolidated Doc or from `BrandoInternship2024.zip` when you are drafting privately. Do not transcribe them back into git.
5. On 01-09-2025 the team learned Claude outputs cannot be used to train Amazon models. Do a terms check before any release or further training that uses Claude-informalized corpora.
6. Keep Synthetic Theorem Generation in Lean (https://openreview.net/forum?id=EeDSMy5Ruj) on a separate track. Soonho Kong said TII does not need to know about the informalization paper. Do not put TII approval, FineLeanCorpus, Kimina Prover, or that paper’s synthetic-token items on this paper’s to-do list. The Google Doc “Lean to natural-language math project: open items” is that other paper’s list. Do not treat it as this project’s plan.

# Canonical sources (read these first, in this order)

## Repos

- https://github.com/brando90/lean4ai — primary repo. CS 197 LaTeX: `latex_paper/lean4agi_cs197/`. CS 197 code: `src/lean4agi/`. Public 2026 results: `experiments/RESULTS.md`. This prompt and the Q&A: `experiments/lean2agi_tmlr_2026/`. Pre-split tag and branch, do not delete: `archive/pre-agi4lean-split-2026-11-01`. Round-trip code: `experiments/lean_to_nl_modern_pilot_2026/` on `main`.
- https://github.com/brando90/agi4lean — the autoformalization paper only (“Lean-ing on Quality”). Use it for the compile-versus-faithful result. Do not move the CS 197 informalization code out of lean4ai.

## Paper drafts and where the private numbers live

- Drive preprint (private draft, author block was still unfinished on 11-02-2026): https://drive.google.com/file/d/13wE9QtKFmaNIckxIJhaHg-kde0_e0m5a/view
- Anonymous twin: https://drive.google.com/file/d/1FkuDWxGJS7JdCqQPLoXzXnmABnnqZOwM/view
- Private consolidated tables. This is where internship scores live. Do not copy them into git: https://docs.google.com/document/d/1RC5XGprckO3VNluhWHqiZMXF6gL6UNRVl5ahCRQD6IU/edit
- Open-items Doc. This is the other paper. Use it only as a warning: https://docs.google.com/document/d/1fOxOsIjZXJO-N8iAcnyOZ3HPLZsK2N7Z0PHc9iG2geA/edit

## What Soonho Kong sent (tables, plots, figures, evaluation results)

- Email attachment, 11-01-2026, 3:01 PM PST (America/Los_Angeles): `BrandoInternship2024.zip`. Drive copy: https://drive.google.com/file/d/18xMSvn4_FK1zwIMXfG5LJTenzoOJ6sg3/view
- The README inside the zip is the inventory. The file is Quip markdown (proposal, talks, an evaluation table, journals, checkpoint tables, case studies, figures). It is not a PDF of tables, and it is not the generated training corpus.
- Prefer the consolidated Doc’s corrected numbers over raw journal percentages when you draft privately. Do not paste either set into the public repo.

## CS 197 writeups (the course is CS 197, not CS 187)

- LaTeX in-repo: https://github.com/brando90/lean4ai/tree/main/latex_paper/lean4agi_cs197
  Title: “Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration”.
  Authors after 11-27-2026: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda (senior, last).
  Models: Gemma-7B, Mistral-7B, GPT-3.5. Informalizers: Mistral-7B, Claude-3. Datasets already in `src/lean4agi/`: a Claude set of about 101,256 tokens and a Mistral set of about 250,991 tokens, from LeanDojo full proofs. The category tables in that LaTeX are public because they are already in the repo. The 2026 consolidated Doc downgrades them: per-category samples are small, so do not treat the differences as reliable.
- Second student PDF on Drive, a different team: https://drive.google.com/file/d/1ltpVmdmbTH7S69h4y51Sor1okum4_t6a/view
  Dated 06-14-2024. Authors: Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh (Stanford).
  Model: Llama 3 8B with Unsloth QLoRA. Informalizer: DeepSeek-Math-7B-Instruct. Dataset: the public set https://huggingface.co/datasets/AI4M/leandojo-informalized. Their PDF reports MATH 15.2% baseline, 18.3% after informalized data, 10.4% on raw formal traces, and calls the result preliminary. An internship journal line about a collaborator QLoRA checkpoint uses a different MATH pair. Those internship numbers stay in the private Doc. Do not collapse the two pairs.
- Do not treat Andrea Yu’s annotated-197C Veribench PDF as part of this project.

## Public data already cited

- https://huggingface.co/datasets/AI4M/leandojo-informalized
- https://huggingface.co/datasets/akjadhav/leandojo-lean4-formal-informal-strings
- https://zenodo.org/records/10114185 (LeanDojo Lean 4)
- Hugging Face org https://huggingface.co/AI4M

# What to build

Stay in https://github.com/brando90/lean4ai. Do not open a third overlapping repo.

1. **CS 197 paper.** Keep `latex_paper/lean4agi_cs197/` and `src/lean4agi/` as the historical snapshot, with Brando Miranda last. Destination: Stanford Library technical report when the writeup is ready. Do not retitle it into the joint paper.
2. **Joint paper.** Continue the lean2agi draft. The narrative can cover the CS 197 experiments, the AWS internship evaluation (07-08-2024 to 10-11-2024, manager Soonho Kong), and the 2026 Lean-checked fidelity filter. Author block: Brando Miranda, Soonho Kong, Zhizhen Qin, until the pending people confirm. If Model P / Olympus numbers are not cleared, the public paper gets a clearly marked “proprietary 8B model, results omitted pending approval” stub. Do not paraphrase the withheld scores into the prose.
3. **Honest limitations.** Say what the private sources already support, without printing withheld scores in git: format shift was not tested with a no-Lean control; recipes for the main 2024 corpus runs were not recorded; the fidelity filter has not been applied to the corpora that were fine-tuned on; three Claude-informalized corpora need a terms check; Model P has no no-Lean control, so no effect is isolated. The zip does not contain the raw training corpus, and a later larger corpus mentioned in the private notes was not in the zip. That is a missing artifact, not a delivery Soonho Kong still owes.
4. **Engineering tree.** A later session may add a clean 2026 pipeline under this experiment folder: informalize, optional Lean-checked round-trip filter, fine-tune with a recorded recipe, evaluate with seeds checked in. Record every hyperparameter. Public versus private stays as in `experiments/RESULTS.md`.
5. **Modernization, only after Brando Miranda approves compute, and only on a public license-clean corpus.** The obvious candidate is AI4M/leandojo-informalized, which did not use Claude. Include the missing control: no extra data, informalized Lean, and if the license allows a matched-size natural-language math corpus. Apply the Lean-checked filter to text you actually train on. The 167/200 (83.5%) Mathlib round trip in `experiments/RESULTS.md` is a lower bound on a modern pilot, not on the 2024 training sets. Do not sell Qwen3 ProofNet compile pass@k as evidence that informalization helps natural-language math. It is a compile rate.

# Paper-writing rules

- Keep the working title and the “mostly negative” claim. Do not flip it to a positive claim unless a new controlled run justifies it.
- Venue order is locked: Stanford Library technical report for both papers once ready; TMLR only for the final joint paper after that deposit. Do not submit either paper in this task.
- Cite both CS 197 writeups accurately, including small samples and mixed results. Keep the downgrade of the Gemma / Mistral / GPT-3.5 category tables.
- Corrected internship numbers live in the consolidated Doc. Use them only in private drafts. Do not copy journal typos into either place.
- The Pantograph scaling plan (`experiments/pantograph_sft_scaling_2026/`) is a different study. Do not retarget it in this task.

# Engineering deliverables for a later session (do not start a training run)

1. Point the experiment README at every source above and state public versus private. The 11-27-2026 README, this prompt, and `qa.md` are that index.
2. A reproduction checklist for: (a) `src/lean4agi`, (b) the public AI4M corpus, (c) `experiments/qwen3_repro_2026_11_01` (the original script did not run as written and was replaced), (d) the 200-statement round trip in `experiments/lean_to_nl_modern_pilot_2026/`.
3. A written experiment plan for the license-clean runs, with recipe, seeds, controls, and success criteria. Wait for Brando Miranda before spending serious compute.
4. An author block that matches the 11-27-2026 split, with Joseph Rotella and Leonardo de Moura listed as pending asks, not as authors.
5. Do not commit Amazon-internal tables, API keys, Model P numbers, or Claude-derived training dumps.

# Definition of done

- The two-paper authorship and the Stanford Library then TMLR order are recorded, and the public files do not contain internship scores.
- New files for this project are in an experiment folder on `main`, not on a fresh feature branch.
- No one is waiting on Soonho Kong for a raw corpus. The zip’s tables, plots, figures, and evaluation results are the handoff.
- No submission, no public release of internship numbers, no training run that violates the Claude terms note, and no mixing of the TII paper into this one.

TL;DR: Two papers on informalized Lean proofs: Brando Miranda is last on the CS 197 paper and first on the joint paper with Soonho Kong and Zhizhen Qin; Stanford Library for both, then TMLR for the joint paper only; new work goes in an experiment folder on `main`; the Amazon handoff is the existing zip of tables and figures, and those scores stay out of the public repo.
