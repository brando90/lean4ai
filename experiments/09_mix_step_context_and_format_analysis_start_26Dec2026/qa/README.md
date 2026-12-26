# Manuscript-update QA (round robin, non-Anthropic), 12-26-2026

Scope: the joint-paper update in `latex_paper/lean2agi_tmlr_2026/` that adds the public 2026 controlled results (Exp 01-09), reviewed before commit on top of `d8278ab`.

Picker: `pick_account.py --snapshot ~/agent-sync/round-robin/accounts.json --exclude personal-claude,vals-claude,stanford-claude,stair-enterprise-claude`. Picks: cursor-ultra (seed ltnm8a) and grok-ultra (seed ltnm8b), the same shared pool; fallbacks personal-codex, vals-codex, personal-google-agy. No Anthropic/Claude lane was used.

| Lane | Reviewer | Verdict |
|---|---|---|
| cursor-ultra | Cursor agent, grok-4.7-high, run on Brando's Mac (the box CLI is not logged in) | PASS WITH FIXES; no numerical mismatches; ICML 2027 Borderline Reject; award No; venue TMLR |
| personal-codex | Codex CLI, gpt-6.3-astra, read-only sandbox, Mac | PASS WITH FIXES; ICML 2027 Borderline Reject; award No; venue TMLR |
| personal-google-agy | agy, gemini-4-carbon-high, plan mode | No review returned: output stayed at its opening summary for over 9 minutes and was abandoned |

## Fixes applied after review

- "removes most of the answer-format penalty" changed to "about half" (Exp 03 recovery 55%).
- "preregistered sequence ... Exp 01-09" narrowed: preregistered decision rules for Exp 01, 03, 04, 05, 08a; Exp 02, 06, 07 diagnostics; Exp 09 exploratory.
- Introduction contribution now says the 8M result used the original evaluation prompt.
- Conclusion now names the controlled negative fine-tuning result among the supported contributions.
- Abstract mixture p-value written as 0.0321.
- Provenance comments added to the new section.
- Exp 01 Lean GSM8K mean corrected from 78.07 to 78.06 (3,089/3,957).
- Table column renamed "Dataset tokens"; noted that the Exp 08a 124-step cap matches optimizer updates, not necessarily consumed tokens.
- Noted that Exp 03 used the earlier grader and grader v2.1 starts with Exp 04; base rows are single evaluations.
- Noted the later v2.1 regrade of Exp 01 prediction copies gives -35.33 points instead of the frozen -36.20.
- Exp 06 audit wording: consensus errors are statement or proof errors; consensus statement errors 0/30.
- Supplementary checklist no longer implies all Exp 01 raw predictions are in the repository.

Not changed: author-affiliation lines.
