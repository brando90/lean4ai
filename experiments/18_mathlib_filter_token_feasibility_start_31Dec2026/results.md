# Mathlib token feasibility results (12-31-2026)

**As of 12-31-2026. WIP for scientific feasibility.** The offline checker passed its synthetic tests. The available dated pilot receipts establish a large shortfall for the pilot and leave feasibility of the required Mathlib pool unresolved.

## Published evidence

| Receipt | Finding |
|---|---|
| [Experiment 13 token manifest (12-28-2026)](../13_unconfounded_wave2_and_mix_controls_start_28Dec2026/results/manifest_exp13.json), [Experiment 16 count convention (12-30-2026)](../16_matched_schedule_prefix_start_30Dec2026/PREREG.md) | The 167 pilot survivors supply 71,941 total and 30,215 response tokens before end tokens. At that accounting boundary the shortfall is 1,928,059 total tokens, with 3.60% of the two-million target covered. Including one end token per row gives 72,108 total and 30,382 supervised tokens, leaving 1,927,892 total tokens missing even for one arm. This is a one-pass descriptive count. |
| [Mathlib v4.35.0 pilot (11-29-2026)](../lean_to_nl_modern_pilot_2026/file_context_roundtrip/README.md) | The round-trip statement check passed 167/200 examples (83.5%). This rate describes the pilot. The future arm feasibility depends on the enlarged pool's eligible counts at every exact length pair. Experiment 18 excludes all 200 pilot declarations. |
| [Experiment 14 prompt overlap receipt (12-29-2026)](../14_neutral_filler_low_epoch_and_decontam_start_29Dec2026/results/exp14c_decontam_audit.json) | The historical 167-row arm had 0 normalized exact, 13-word and eight-word prompt hits on both public held-out sets. The unchanged natural-language math control had 0 exact, 7 thirteen-word and 65 eight-word MATH-500 prompt hits (500 questions), and 0, 0 and 5 respectively on GSM8K (1,319 questions). These historical prompt-only counts do not cover enlarged-pool rows or response text. |

There is no authorized enlarged Mathlib export, paired token-length inventory, or complete prompt-only bundle for a fresh overlap check in the pinned Wave 5 input. Real-pool capacity, duplicates and held-out overlaps are unmeasured. No new scientific outcome was evaluated.

## Synthetic implementation verification

- **21/21 tests passed** on Python 3.11.6. The bounded matcher agreed with exhaustive enumeration on 1,296 small budget cases. The tests exercised pilot exclusion, duplicate groups, both fields of the held-out screen, incomplete rows, failure on altered inputs and exact length matching.
- **3/3 synthetic seeds passed** at the real token target. A 4,100-row fixture provided 2,000 rows, 2,000,000 total tokens, and 800,000 supervised tokens per arm. Each seed produced 63 equal optimizer update batches per arm, ending with 16 rows. There were zero repeated rows within and across arms in each seed.
- **Shortfalls failed closed.** A fixture with 1,024 matched tokens of capacity could supply only 960 against a 1,000-token exact target, leaving a 40-token shortfall. A separate full-target command test on two rows reported a 1,999,990-token shortfall and emitted zero seed plans.

## Remaining gate

Supply the authorized v4.35.0 pool with its frozen round-trip receipt and independently verified pinned tokenizer counts, plus verified question-only exports for both public tasks. Run the [offline command](README.md#commands). Require an exact match and audit the batches against the prospective trainer before training. The [preregistration](PREREG.md) keeps the unchanged base and natural-language math controls, frozen evaluation settings and predeclared outcome criteria.
