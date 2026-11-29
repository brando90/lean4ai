**Doc link:** <https://github.com/brando90/lean4ai/blob/main/slides/lean2agi_phd_defense_style/README.md>
**Date:** 11-29-2026
**TLDR:** Public-safe 15-slide research talk deck (10 main Stanford PhD-defense-style slides + 5 executive backup summary slides `BACKUP · 1/5`–`5/5`) for the joint Lean-to-natural-language paper, built from `main` (`latex_paper/lean2agi_tmlr_2026/` and `experiments/RESULTS.md`) with 4 verified 300-DPI charts and Trigger Rule 40 synchronized `.pptx.pdf`, `.pptx.md`, and `.slide-sync.json` siblings.

# lean2agi Defense-Style Talk Deck + 5 Backup Summary Slides

## Deliverables
- **PowerPoint deck (`.pptx`, ready for Google Slides upload):** [`lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx`](lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx)
- **Synchronized PDF sibling (`.pptx.pdf`):** [`lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx.pdf`](lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx.pdf)
- **Synchronized Markdown sibling (`.pptx.md`):** [`lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx.md`](lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx.md)
- **Chart generator script:** [`generate_charts.py`](generate_charts.py) → [`charts/`](charts/) (`fig1_headline_overview.png` .. `fig4_mathlib_staleness.png`, 300 DPI)
- **Deck builder script:** [`build_deck.py`](build_deck.py)
- **Sync manifest (repo root):** [`../../.slide-sync.json`](../../.slide-sync.json)

> **Note on Google Slides & Agent Sync Drive filing:** Automatic upload to Google Slides / Google Drive is pending a local Google OAuth refresh on this Mac (`gslides`, `gdrive`, `google-drive` MCP, and `~/keys/gspread_authorized_user.json` all returned expired/missing OAuth credentials on `11-29-2026`). Upload [`lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx`](lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx) into Google Slides after re-authenticating.

---

## Source Commit & Canonical Data

All claims, numbers, citations, and caveats trace directly to `main` (paper base commit [`0ca10de`](https://github.com/brando90/lean4ai/commit/0ca10de) plus synchronized `11-29-2026` hypothesis/QA updates):
- Paper LaTeX & verified bibliography: [`latex_paper/lean2agi_tmlr_2026/`](../../latex_paper/lean2agi_tmlr_2026/) (`references.bib`, `main.tex`, `00_main_tmlr_2026.tex`, `00_main_arxiv.tex`)
- Canonical results & uncertainty notes: [`experiments/RESULTS.md`](../../experiments/RESULTS.md)
- ProofNet-v3 `Qwen3` reproduction (`N=100`, Lean `4.15` + Mathlib, no differential testing): [`experiments/qwen3_repro_2026_11_01/README.md`](../../experiments/qwen3_repro_2026_11_01/README.md)
- Modern Mathlib `v4.35.0` round-trip fidelity pilot (`n=200`, Lean-checked, no differential testing) & staleness audit: [`experiments/lean_to_nl_modern_pilot_2026/README.md`](../../experiments/lean_to_nl_modern_pilot_2026/README.md)
- Negative control (mismatched-task compile rates `94.5%` ProofNet / `99.1%` MiniF2F vs. `pass@1` exact match `<= 0.3%`): `brando90/agi4lean` `experiments/03_passk_small_models/`
- Joint paper governance decisions: [`experiments/lean2agi_tmlr_2026/qa.md`](../../experiments/lean2agi_tmlr_2026/qa.md)

---

## 15-Slide Map (10 Main + 5 Backup Executive Summary)

| Slide | Corner Tag | Role | Core Takeaway |
|---|---|---|---|
| 1 | `STANFORD RESEARCH TALK · NOVEMBER 29, 2026` | Title | Public evaluation of informalized Lean proofs for natural-language math (`11-27-2026` author lock: Brando Miranda, Soonho Kong, Zhizhen Qin) |
| 2 | `THE PROBLEM` | Problem & Evidence Labels | Compile-only checks accept `94.5%` mismatched ProofNet (`99.1%` MiniF2F); `18.3%` (`9,130/50,021` HF rows; `9,129/50,020` distinct) of 2023 names disappeared; strict `Lean-checked` / `benchmark score` / `reading` discipline |
| 3 | `HEADLINE RESULT` | Executive Result & Caveats | `Qwen3-8B-Base` reaches `0.995` compile `pass@100` (`no DT`) while round-trip Lean filtering retains `167/200` (`83.5%`, 95% Wilson CI `[77.7%, 88.0%]`, `p-val=n/a`) survival (`fig1_headline_overview.png`) |
| 4 | `METHOD` | Round-Trip Survival Gate | Blind re-formalization with short file context + Lean 4 equivalence (`Tier 1` definitional, `Tier 2` `aesop`/`simp_all`) + planned 3-condition causal criteria |
| 5 | `RESULT · COMPILE` | ProofNet-v3 `pass@k` & Checker Audit | `Qwen3-1.7B/4B/8B-Base` compile `pass@100 = 0.967–0.995` (`177–182/183`, Lean `4.15`, `no DT`), gold compiles `183/183`, retracted `11-01-2026` morning batch fixed + verified 1-by-1 (`48/48`, `48/48`, `78/78`) (`fig2_qwen3_passk.png`) |
| 6 | `RESULT · FIDELITY` | Round-Trip Breakdown & Limits | `116` Tier 1 (`58.0%`) + `51` Tier 2 (`25.5%`) = `167/200` (`83.5%` `[77.7%, 88.0%]`); `245/299` pre-filter; supersedes LLM reading (`196/200` OK); statement-only round-trip survival / automated fidelity proxy pending human audit (`fig3_roundtrip_breakdown.png`) |
| 7 | `RESULT · STALENESS` | Mathlib `v4.35.0` Drift Audit | `9,130/50,021` legacy HF rows (`9,129/50,020` distinct, `18.3%`) missing in `v4.35.0`; `184,248/264,717` (`69.6%`) `v4.35.0` theorems unseen vs. full 2023 Benchmark 4 list (`fig4_mathlib_staleness.png`) |
| 8 | `HISTORICAL` | Historical CS 197 Runs | Separate record of Writeup A (`latex_paper/lean4agi_cs197/`, `6–26` tasks/category unreliable) and Writeup B (`06-14-2024` preliminary QLoRA on `AI4M/leandojo-informalized`) |
| 9 | `WITHHELD & LIMITS` | Withheld 2024 AWS Evaluations & Confounds | 2024 AWS open/proprietary evaluations omitted pending written clearance; 5 structural confounds (missing no-Lean/seed controls, unrecorded recipes, unfiltered text, Claude terms `01-09-2025`, toolchain mismatch) |
| 10 | `SYNTHESIS & NEXT STEPS` | Publication Order & Action Queue | Ready deliverables (`main`), open approvals (`AWS`, Rotella, de Moura, CS 197 roles), Stanford Library -> TMLR path, planned controlled run + separate unstarted Pantograph SFT plan |
| 11 | `BACKUP · 1/5` | Main Takeaways | Standalone 4-card executive synthesis (headline claim, mechanism/staleness, mitigation, boundary conditions) |
| 12 | `BACKUP · 2/5` | Core Result 1 (Compile vs. Fidelity) | Standalone ProofNet-v3 table (`1.7B/4B/8B`), mismatched-task control (`94.5%` ProofNet / `99.1%` MiniF2F vs. `<= 0.3%` exact match), 1-by-1 audit, point-estimate caveat |
| 13 | `BACKUP · 3/5` | Core Result 2 (Round-Trip & Staleness) | Standalone `v4.35.0` round-trip table (`167/200 = 83.5%` `[77.7%, 88.0%]`, `p-val=n/a`, no DT), pre-filter (`245/299`), and HF (`50,021` rows / `50,020` distinct) vs. full 2023 benchmark staleness table |
| 14 | `BACKUP · 4/5` | Boundary Conditions & Controls | Standalone separation of CS 197 Writeup A & Writeup B, withheld 2024 AWS open + proprietary 8B rows, terms boundaries, and planned 3-condition control design |
| 15 | `BACKUP · 5/5` | Related Work & Novelty | Standalone 4-stream literature matrix verified word-for-word against `references.bib`, paired with Section 1 contributions |

---

## Privacy & Scope Boundaries

- **Withheld 2024 AWS results:** Zero Amazon 2024 internship benchmark scores, zero private corpus sizes, zero internal model codenames, and no raw archive filenames appear on slide faces, tables, charts, or notes (`"a proprietary 8B model (results omitted pending written collaborator approval)"`).
- **Locked `11-27-2026` authorship:** Brando Miranda (Stanford University, first author), Soonho Kong (Amazon Web Services), Zhizhen Qin (Amazon Web Services). Pending invitations (Joseph Rotella, Leonardo de Moura) stay off the Slide 1 author block.
- **Project separation:** Separate unstarted Pantograph supervised fine-tuning (SFT) scaling work and unrelated theorem-generation work stay outside this report. `latex_paper/lean4agi_cs197/` was untouched.

---

## Rebuild & Sync Commands

Always run with `--no-project` so `uv` does not resolve root `pyproject.toml` into `.venv/` or `uv.lock`:

```bash
uv run --no-project --python 3.12 --with matplotlib --with numpy python3 slides/lean2agi_phd_defense_style/generate_charts.py
uv run --no-project --python 3.12 --with python-pptx --with matplotlib --with Pillow python3 slides/lean2agi_phd_defense_style/build_deck.py --max-slide 15
python3 ~/agents-config/scripts/sync_slide_decks.py slides/lean2agi_phd_defense_style/lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx
python3 -m zipfile -t slides/lean2agi_phd_defense_style/lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx
python3 ~/agents-config/scripts/sync_slide_decks.py --check
python3 ~/agents-config/scripts/sync_slide_decks.py --check-staged
```

---

## Mid QA (`11-29-2026`)

Reviewed against base commit `0ca10de` across `slides/lean2agi_phd_defense_style/`, `.slide-sync.json`, and `CLAUDE.md` (CLI-only, zero API keys):

1. **Stage 1 (`codex` CLI `gpt-6-astra`, `high` reasoning effort):** Found 1 blocker (naming an excluded external theorem-generation project on Slide 14 / README), 5 majors (`50,021` HF rows / `50,020` distinct names vs. `bm_names.txt` `80,469/264,717` population distinction; unsupported causal wording on Slide 15; unsupported registration claim vs. `"planned"` wording on Slide 14; `>90 pp validity gap` subtraction wording on Slide 12; `MMLU college mathematics` scope + `benchmark score` label on Slide 14), and 3 minors (first-use expansions for `CI`/`CS`/`PDF` & Backup 5 note venues, round-trip phase-2 token cost note on Slide 6, and `README.md` / `CLAUDE.md` slide-map sync). All 9 findings verified against sources, fixed in `generate_charts.py`, `build_deck.py`, `README.md`, and `CLAUDE.md`, rebuilt, and visually re-checked.
2. **Stage 2 attempt (`claude` CLI `claude-fable-5-1`, `max` effort):** Failed CLI authentication (`Failed to authenticate: this login reached its time limit and cannot be renewed`).
3. **Stage 2 completed (`codex` CLI `gpt-6-astra`, `ultra` reasoning effort, fresh-context adversarial pass):** Returned `VERDICT: FAIL` (`CRITICAL_ISSUES: 0`, `MAJOR_ISSUES: 1`, `STRUCTURAL: PASS`) with 1 major finding and 1 minor finding:
   - *Major (fixed in slides/charts/README, and subsequently synced into `latex_paper/lean2agi_tmlr_2026/` & `experiments/RESULTS.md` on `11-29-2026`):* Identified recorded Tier-2 survivor `p167` (`IsRightContinuous.inv₀` in `experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2.jsonl:135`), whose English text misstates `{z : x <= z}` vs. `{z : x < z}` on an arbitrary preorder while blind re-formalization restores `IsRightContinuous` (mathematical reading, not newly Lean-checked). Tightened Slides 3, 4, 6, 10, 11, 13, `fig1`, `fig3`, `README.md`, `latex_paper/lean2agi_tmlr_2026/`, and `experiments/RESULTS.md` to report `167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%])` as **verified round-trip survival (automated fidelity proxy pending human audit)** rather than an unconditional fidelity bound on English statements.
   - *Minor (fixed):* Expanded `bf16` (`Brain Floating Point 16`), `API` (`Application Programming Interface`), `NeurIPS`, and `ACL` in Slides 5, 12, and 15 speaker notes.
4. **Post-reconciliation verification:** Re-generated charts & `.pptx`, re-ran `sync_slide_decks.py`, inspected modified rendered PNGs (`slide-03`, `slide-04`, `slide-06`, `slide-10`, `slide-11`, `slide-13`, `slide-15`), passed `zipfile -t` and scoped `python3 ~/agents-config/scripts/sync_slide_decks.py --check slides/lean2agi_phd_defense_style/lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx` (exit `0`; note repo-wide `--check` exits `1` because untouched concurrent commit `1f9c7e5` left `slides/lean_to_nl_math_defense_2026/lean-to-nl-math-defense-deck.pptx` without `.slide-sync.json` siblings; `--check-staged` before `1f9c7e5` exited `0`), and verified privacy/jargon greps clean. Also completed `agy` Stage 1 (`gemini-4-carbon-high`) and Stage 2 (`gemini-pro-orchestrator`) hypothesis QA documented in [`experiments/lean2agi_tmlr_2026/HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md`](../../experiments/lean2agi_tmlr_2026/HYPOTHESIS_CRITICAL_AUDIT_11-29-2026.md).
