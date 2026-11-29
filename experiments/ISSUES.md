# Repo tracking: branches, pull requests, and issues (11-29-2026)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/ISSUES.md>

**Date:** 11-29-2026

**TLDR:** Open work for `brando90/lean4ai` lives in experiment folders on `main`, not in feature branches, pull requests, or GitHub issues. Verified on `11-29-2026`: `0` open PRs (`#2`–`#6` all closed/merged into `main`), `0` open GitHub issues (`#1` closed), `0` feature branches (`origin` holds only `main` + protected `archive/pre-agi4lean-split-2026-11-01`), and `0` unapproved 2024 AWS or proprietary 8B scores in git.

Brando prefers experiment folders on `main` over feature branches, pull requests, and GitHub issues, matching his other projects. `CLAUDE.md`, `AGENTS.md`, `.cursor/rules/`, and [`experiments/README.md`](README.md) enforce the same rule.

## Open pull requests

None on 11-29-2026.

## Closed pull requests

All five were already closed. None needed a new merge.

| PR | State | Head at close | Tip now | What happened |
|---|---|---|---|---|
| https://github.com/brando90/lean4ai/pull/2 | merged 03-18-2024 | `backtranslation` | `50336ed`, ancestor of `main` | On-the-fly backtranslation. Already in history. |
| https://github.com/brando90/lean4ai/pull/3 | merged 03-18-2024 | `gemma-train` | `112a677`, ancestor of `main` | Training-data pipeline. Already in history. |
| https://github.com/brando90/lean4ai/pull/4 | closed, not merged by GitHub | `claude/llm-formal-proofs-3SCX4` | `9cf762d`, ancestor of `main` | The tip commit is already in `main`'s history, so there was no unique tree left to copy. |
| https://github.com/brando90/lean4ai/pull/5 | merged 10-26-2026 | `ub9/audit-cs197-latex-10-26-2026` | `1794874`, ancestor of `main` | CS 197 LaTeX note. Already in history. |
| https://github.com/brando90/lean4ai/pull/6 | merged 11-09-2026 | `at2657-automation-rules` | `ea660ab`, ancestor of `main` | Automation-job rules. Already in history. |

## Branches

Kept:

- `main`
- `archive/pre-agi4lean-split-2026-11-01` at `09f27d6`, also the tag of the same name. This is the pre-split tree. Do not delete the tag or the branch.

Folded onto `main` in this change:

- `exp/lean-to-nl-modern-pilot` at `bcce657` (4 commits not in `main`: `f1fb065`, `a88fa28`, `9154acd`, `bcce657`). The tree is now `experiments/lean_to_nl_modern_pilot_2026/`. It is the 200-pair Mathlib v4.35.0 pilot and the Lean-checked round trip (167/200). No AWS or proprietary 8B tables were in that tree.

Recorded, not applied, because a later decision supersedes it:

- `ub9sc/add-senior-authors` at `efe5636` would add Brando Miranda (`brando9@stanford.edu`) and Sanmi Koyejo (`sanmi@cs.stanford.edu`) after the three CS 197 student authors. `main` already lists Brando Miranda last, without Sanmi Koyejo, by the 11-27-2026 decision. Sanmi Koyejo stays off that author block. The proposal is preserved here so deleting the branch does not drop the context.

Already contained in `main` (no unique commits), so the branch ref is only a pointer:

- `at2657-automation-rules` `ea660ab`
- `backtranslation` `50336ed`
- `claude/llm-formal-proofs-3SCX4` `9cf762d`
- `gemma-train` `112a677`
- `ub9/audit-cs197-latex-10-26-2026` `1794874`

## GitHub issues

### Issue 1: Mistral craziness

- URL: https://github.com/brando90/lean4ai/issues/1
- Opened 02-08-2024 by shanemion. No comments.
- Body: https://www.reddit.com/r/Oobabooga/comments/194jbcv/what_in_the_world_is_up_with_mistral_models/
- Context: a note from the CS 197 Mistral fine-tuning period (`src/lean4agi/`). It is not a 2024 AWS result and contains no proprietary 8B numbers.
- Status: **Closed on GitHub** (verified via `gh issue view 1 --repo brando90/lean4ai` on `11-29-2026`; `gh issue list --state open` returns `0` open issues) and archived here on `main`. New follow-ups go in an experiment folder, not a new GitHub issue.

## Still open, and not a GitHub issue

- Joseph Rotella and Leonardo de Moura have not confirmed authorship.
- CS 197 student authorship on the joint paper is undecided.
- Stanford Library deposits are not done.
- 2024 AWS scores, including the proprietary 8B model, stay out of git until Soonho Kong and Zhizhen Qin approve them.
