1. "A preregistered single-seed GPU follow-up (`PREREG_followup.md`) tests the format part directly" and "(tested by the follow-up)" -> "is designed to test whether an answer-format instruction recovers part of the deficit (preregistered, not yet run)". The follow-up changes the eval prompt, not the training data, so it does not test the format-drift mechanism directly. It also has not been run.
2. "It is not due to missing answers, though the fallback parser adds noise." -> "Missing answers cannot be assessed on GSM8K, because the trailing-number fallback always extracts an answer." This contradicts the format row, which says GSM8K "says little about format".
3. "likely underlies the control's gain" -> "may underlie the control's gain (untested)".
4. "Decisions (frontier consensus; ...)" -> "Decisions (2-of-3 majority; ...)". Claude dissented, so "consensus" contradicts the table and the Next step section.
5. "See commit message / update below" (Status, `--full-nl` row) -> "Pending; no result recorded yet". No update appears below, and the README relies on this check for the reconstruction claim.

**TL;DR:** Five fixes remain: the follow-up's scope, the GSM8K "not due to missing answers" claim, "likely underlies", "consensus", and the dangling `--full-nl` status.
