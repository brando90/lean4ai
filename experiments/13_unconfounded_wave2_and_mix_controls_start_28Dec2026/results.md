# Exp 13 — Unconfounded Response-Token-Matched Wave 2 Prompt Isolation (All 167 Survivors) & Exp 10 Additive Content-Harm Control

**Status:** IN_PROGRESS (`12-28-2026`, preregistered in [`PREREG.md`](PREREG.md), preparing launch on SNAP `mercury2.stanford.edu` GPUs `6` and `7`)
**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results.md>
**Evidence label:** **benchmark score** (instructed-boxed MATH-500 `n=500`, GSM8K `n=1,319`, frozen grader v2.1 + 0-shot option log-probability MMLU Math `n=470`; no Lean check; no differential testing).

## Live Run Status

- **Host / Hardware:** `mercury2.stanford.edu`, `2× NVIDIA RTX A4000 16 GB` (`GPU 6`: `GPU-c1d20954-a0d3-0071-024a-722941972831`; `GPU 7`: `GPU-ad340bcc-5ba4-cf96-39ee-de2ff56866fe`), exact same host/venv/model cache as Exp 04, Exp 05, Exp 08a, Exp 10, and Exp 12.
- **Part 13A (`6` cells, exact `167/167` survivors, exact `30,215` supervised response tokens, `60` updates, seeds `42, 43, 44`):** `wave2_all167_nlprompt` vs. `wave2_all167_idprompt`.
- **Part 13B (`3` cells, exact `372,643` NL tokens = `mix_63steps` NL dosage, 1 epoch / `~24` updates, seeds `42, 43, 44`):** `nl_373k_1epoch`.
- **Results:** Pending completion (live log updated as cells finish).
