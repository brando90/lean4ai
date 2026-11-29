# Q&A: Lean-to-natural-language papers (11-27-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/lean2agi_tmlr_2026/qa.md>

**Date:** 11-27-2026

**Google companion:** <https://docs.google.com/document/d/1yAL2f4eUFf_W4x7JC_JY1e7RnF7QosHayMbraZ-F3F4/edit>

**TLDR:** Brando Miranda is senior author of the CS 197 paper and first author of the joint Lean-to-natural-language paper. Both go to the Stanford Library once ready; the joint paper then goes to TMLR. The Amazon “data” Soonho Kong sent is the tables, plots, figures, and evaluation results in `BrandoInternship2024.zip`, not a raw training corpus, and those scores stay out of this public repo.

This file updates the 11-26-2026 source note with Brando Miranda’s 11-27-2026 decisions. The paste-ready agent prompt is `experiments/lean2agi_tmlr_2026/mega_prompt.md`. Internship benchmark scores and Model P (Olympus) numbers are omitted on purpose. They live in the private consolidated Doc: https://docs.google.com/document/d/1RC5XGprckO3VNluhWHqiZMXF6gL6UNRVl5ahCRQD6IU/edit

The Google Doc “Lean to natural-language math project: open items” (https://docs.google.com/document/d/1fOxOsIjZXJO-N8iAcnyOZ3HPLZsK2N7Z0PHc9iG2geA/edit) is the other paper (Synthetic Theorem Generation). It is not this Q&A.

## Decided on 11-27-2026

**Q. Where do finished repo edits go?**

**A (TLDR):** Into an experiment folder on `main`.

**Detail.** As of 11-27-2026, Brando Miranda’s preference for `brando90/lean4ai` is experiment folders on `main` over feature branches. Agents-config Trigger Rule 81 says the same thing: push finished work directly to `main`. If the host cannot push to `main` and forces a pull-request branch, open that pull request against `main` and say so. Never force-push `main`. As of 11-29-2026 the same preference covers GitHub issues: track work in an experiment folder or in `experiments/ISSUES.md`, not in a new issue. The archive tag and branch `archive/pre-agi4lean-split-2026-11-01` stay. The round-trip code is `experiments/lean_to_nl_modern_pilot_2026/` on `main`. New experiment work does not get a new feature branch. The project copies of this rule are `CLAUDE.md` and `AGENTS.md`.

**Q. Who is the senior author of the CS 197 paper?**

**A (TLDR):** Brando Miranda, last.

**Detail.** The in-repo paper is “Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration” (`latex_paper/lean4agi_cs197/`). Author order: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda. Student names were already in `main.tex`. Brando Miranda’s 11-27-2026 decision adds him as senior (last) author. Soonho Kong, Zhizhen Qin, Joseph Rotella, and Leonardo de Moura are not authors of this paper.

**Q. Who is first author of the joint paper, and who is confirmed?**

**A (TLDR):** Brando Miranda is first; Soonho Kong (AWS) and Zhizhen Qin (AWS) are confirmed; Joseph Rotella and Leonardo de Moura are not confirmed.

**Detail.** Working title: “Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter”. Order until someone else confirms: Brando Miranda, Soonho Kong (AWS), Zhizhen Qin (AWS). Soonho Kong’s 11-02-2026 email already named those three and said to ask Joseph Rotella (Northeastern University). Leonardo de Moura was invited the same day; the 11-26-2026 mailbox search found no reply. AWS credit stays the two co-author lines. Do not invent an extra acknowledgment.

**Q. Where are the two papers published, and in what order?**

**A (TLDR):** Both go to the Stanford Library once ready; the final joint paper then goes to TMLR.

**Detail.** Stanford Library means the Stanford Digital Repository technical report. TMLR means Transactions on Machine Learning Research. The CS 197 paper is not routed to TMLR by this decision. Do not submit either paper until it is written and, for anything that includes internship results, until Soonho Kong and Zhizhen Qin have approved the public text. `experiments/pantograph_sft_scaling_2026/` is a separate plan and was not retargeted.

**Q. What did Brando mean by Soonho’s Amazon “data”?**

**A (TLDR):** The tables, plots, figures, and evaluation results already in `BrandoInternship2024.zip`, not a raw training corpus.

**Detail.** Soonho Kong attached that zip on 11-01-2026 (Drive: https://drive.google.com/file/d/18xMSvn4_FK1zwIMXfG5LJTenzoOJ6sg3/view). It is Quip markdown: proposal, talks, an evaluation table, journals, checkpoint tables, case studies, and figures. It has no PDF and it does not contain the generated training set. A later larger corpus is mentioned in the private notes and was not in the zip. That gap is not a pending delivery from Soonho Kong. Do not write the plan as if generated data is still expected from him.

**Q. What stays out of the public repo?**

**A (TLDR):** Amazon-internal scores, including Model P (Olympus), until Soonho Kong and Zhizhen Qin approve them.

**Detail.** Same boundary as `experiments/RESULTS.md`. The public file may say those runs exist and are held back. It must not gain the scores. The TII / Synthetic Theorem Generation paper stays out of scope. Soonho Kong said TII does not need to know about this informalization work.

## Answered from the 11-26-2026 sources

**Q. What is the project, in one sentence?**

**A (TLDR):** Test whether informalizing verified Lean 4 proofs into natural-language problem–solution text, then fine-tuning on that text, improves natural-language math, and whether Lean can check the informalizations.

**Detail.** Benchmarks named in the sources: MATH, GSM8K, Putnam, and MMLU math subsets. The 2026 addition is a Lean-checked fidelity filter.

**Q. Is there a GitHub repo for the Soonho / Amazon work?**

**A (TLDR):** The public repo is lean4ai; the internship scores are not in it.

**Detail.** https://github.com/brando90/lean4ai holds the CS 197 paper, the CS 197 code, and the public 2026 results. The zip and the private consolidated Doc hold the 2024 evaluation artifacts. No public repo named “amazon-data” or “soonho” was found. Internal training code was described as config on Amazon’s code host, not as something in the zip.

**Q. Did Brando mean CS 187?**

**A (TLDR):** No. The course is CS 197.

**Detail.** The 11-26-2026 search of Gmail, Outlook, Drive, and GitHub found no CS 187 / CS187 source. The internship proposal calls the class CS197.

**Q. Which CS 197 writeups exist?**

**A (TLDR):** Two informalization writeups; Veribench is a third, different project.

**Detail.** (1) Jadhav, Mion, Padmanabhan, and, as of 11-27-2026, Brando Miranda last. Gemma-7B, Mistral-7B, GPT-3.5. LaTeX in `latex_paper/lean4agi_cs197/`. (2) Mlauzi, Reinoza, Nafi, Singh, PDF dated 06-14-2024, Llama 3 8B with Unsloth QLoRA and DeepSeek-Math-7B-Instruct, public corpus AI4M/leandojo-informalized. Andrea Yu’s annotated-197C file is a Veribench proposal. Jakob Nordhagen and Michael Souliman mail about a CS 197 writeup referred to the autoformalization paper now in `brando90/agi4lean`, not this informalization paper.

**Q. What did the CS 197 old-model experiments show?**

**A (TLDR):** The in-repo category tables look mixed and are not reliable; the June PDF calls its Llama 3 result preliminary.

**Detail.** The Jadhav / Mion / Padmanabhan MATH-category tables are already in the public LaTeX. The consolidated Doc downgrades them because each cell has a small number of tasks. The June PDF reports MATH 15.2% baseline, 18.3% with informalized data, and 10.4% with raw formal traces, and MMLU college mathematics 38% baseline, 41% informalized, 34% formal. Those authors call it preliminary. The internship journal’s collaborator QLoRA MATH pair is a different number and stays in the private Doc. Do not treat the two pairs as one run.

**Q. What 2026 results should the joint paper keep?**

**A (TLDR):** The Lean-checked numbers already in `experiments/RESULTS.md`, labeled as compile or round-trip, not as a natural-language-math gain.

**Detail.** Qwen3-Base compile pass@k on ProofNet-v3 is Lean-checked compile success, not translation fidelity. In `brando90/agi4lean`, `experiments/03_passk_small_models`, 94.5% of ProofNet gold statements taken from a different task still compile. The Mathlib round trip is 167/200 (83.5%, Wilson 77.7 to 88.0), a lower bound. The first Qwen3 batch from the morning of 11-01-2026 was retracted (errors attributed to the wrong lines) and replaced. `experiments/pantograph_sft_scaling_2026/` is a plan with no results. None of these public results use differential testing.

**Q. Which corpora are public, and which need a terms check?**

**A (TLDR):** The public non-Claude set is AI4M/leandojo-informalized; Claude-informalized corpora need a terms check before release or further training.

**Detail.** On 01-09-2025 the team learned Claude outputs cannot be used to train Amazon models. The private notes name Claude-generated corpora and a later corpus that was not in the zip. Sizes and scores for those private corpora are not repeated here. LNSym examples in the internship notes should be treated as potentially sensitive.

**Q. Where is the joint draft, and what is still rough?**

**A (TLDR):** A 17-page private Drive draft from 11-02-2026; the author block and the recipes were unfinished, and the fidelity filter had not been run on the training text.

**Detail.** Preprint: https://drive.google.com/file/d/13wE9QtKFmaNIckxIJhaHg-kde0_e0m5a/view . Anonymous twin: https://drive.google.com/file/d/1FkuDWxGJS7JdCqQPLoXzXnmABnnqZOwM/view . The draft was also attached to the Leonardo de Moura invitation. Its author block still had blanks. Replace that block with the 11-27-2026 order when you next edit the private draft. Do not commit the draft’s internship tables.

**Q. Did the 10-30-2026 meeting agree this was the project?**

**A (TLDR):** No. Soonho Kong said he thought that meeting was about Synthetic Theorem Generation, and he still sent the internship zip two days later.

**Detail.** Both threads exist. They are not the same paper. TII approval is for arXiving Synthetic Theorem Generation, not a blocker for this informalization paper, according to Soonho Kong’s 11-02-2026 email.

## Still open

**Q. Have Joseph Rotella and Leonardo de Moura said yes?**

**A (TLDR):** Not in the sources. Ask them. Leave them off the author block until they answer.

**Detail.** Zhizhen Qin’s preferred contact line is also not settled beyond the AWS affiliation Soonho Kong stated. Confirm that line with him before camera-ready. Brando Miranda’s email for the CS 197 author block is not in the repo; add it when he confirms the address.

**Q. Are the CS 197 students also authors of the joint paper?**

**A (TLDR):** Not decided. Do not add or drop them on the joint paper quietly.

**Detail.** The 11-27-2026 decision settles Brando Miranda’s role on each paper. It does not say whether writeup A (Jadhav, Mion, Padmanabhan), writeup B (Mlauzi, Reinoza, Nafi, Singh), both, or neither appear as joint-paper authors rather than in the acknowledgments. The in-repo CS 197 author block itself is decided and already includes the three students plus Brando Miranda last.

**Q. Which internship tables may be published?**

**A (TLDR):** None, until Soonho Kong and Zhizhen Qin approve them in writing.

**Detail.** Still needs an explicit yes on: open-model internship tables, whether Model P / Olympus numbers and the name may appear, Claude-informalized corpus release, and LNSym examples. If Model P approval is refused, drop those tables. Do not paraphrase them.

**Q. May a follow-up train on the Claude-informalized corpora outside Amazon?**

**A (TLDR):** Unknown. Someone still has to do the terms check.

**Detail.** The 01-09-2025 note forbids using Claude outputs to train Amazon models. It does not, by itself, clear a public release or a non-Amazon training run.

**Q. How should the joint paper cite both CS 197 writeups without double-counting?**

**A (TLDR):** Cite both, and do not merge the June PDF MATH numbers with the withheld internship QLoRA pair.

**Detail.** The repo’s official CS 197 LaTeX is the Jadhav / Mion / Padmanabhan paper (small MATH slices). The June PDF is a different team, a public dataset, and a Llama 3 QLoRA result. Whether the internship journal’s collaborator checkpoint is that same run is unanswered. Compare splits and scripts before equating them. The private number stays private.

**Q. Write the joint paper now, or wait for new experiments?**

**A (TLDR):** Not decided. The draft can be a careful negative result plus a fidelity filter, or it can wait for controls.

**Detail.** The scientific fork is unchanged by the 11-27-2026 authorship decision: documented recipes, at least two seeds, a no-Lean control, a 2026 base model, and fidelity filtering of the text that was actually used for training. Do not start that compute without Brando Miranda’s yes.

**Q. Who pays for a modernization run, and how far does the fidelity filter go?**

**A (TLDR):** Not decided. No serious compute in the session that only records these decisions.

**Detail.** Open items that remain: hardware and budget; statements only versus informal proofs; one re-formalizer versus several; a 200-example sample versus every row; one Lean and Mathlib version for the merged project (the pilot used Lean v4.35.0; the ProofNet compile rates used Lean 4.15). Also still open: repair `src/lean4agi` or freeze it and put new code in a clean module. The negative-result framing, including not hanging the paper on one unreplicated QLoRA cell, stands unless Brando Miranda changes it.

**Q. Does anyone still need a status note to Soonho Kong and Zhizhen Qin?**

**A (TLDR):** A note was not sent. Send one before any submission that uses their results.

**Detail.** The last substantive email in the 11-26-2026 search is 11-02-2026. Useful contents, when Brando Miranda asks for the email: who is confirmed, who is pending, Stanford Library then TMLR, and that internship numbers stay private until they approve. Do not send that email until he asks.
