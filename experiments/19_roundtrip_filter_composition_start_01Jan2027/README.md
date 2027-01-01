# Round-trip filter composition check (01-01-2027)

**Doc link:** <https://github.com/brando90/lean4ai/blob/main/experiments/19_roundtrip_filter_composition_start_01Jan2027/README.md>

**As of 01-01-2027.** This offline check asks whether the published Mathlib v4.35.0 statement round-trip filter changes which mathematics survives among the 200 historical pilot declarations. It supports the project question of whether Lean-checked informalizations can improve language-model math by testing a composition threat to the planned filtered-versus-random comparison. See the [preregistration](PREREG.md) and [results](results.md).

## Inputs

Read the public pilot files named in the preregistration. The analysis verifies all three input digests, joins `pairs_v2.jsonl` to `roundtrip_status.json` and requires 167 survivors. Character lengths come from the natural-language statement, informal proof and Lean statement fields. The script uses characters for every per-row length comparison. The 200 pilot declarations remain excluded from Experiment 18.

## Commands

Run tests from the repository root.

```bash
python3 -B -m unittest discover -s experiments/19_roundtrip_filter_composition_start_01Jan2027 -p 'test_*.py' -v
```

Reproduce the historical join and composition report from the repository root.

```bash
python3 -B experiments/19_roundtrip_filter_composition_start_01Jan2027/analyze_composition.py \
  --pairs experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2.jsonl \
  --status experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/roundtrip_status.json \
  --survivors experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/pairs_v2_survivors.jsonl \
  --out experiments/19_roundtrip_filter_composition_start_01Jan2027/results/composition_report.json
```

The command writes frozen length-bin edges, then the composition report. Use distinct paths for both outputs and all three inputs. By default, the script writes `frozen_bins.json` beside the report. Set `--bins-out` to choose another path. It does not train a model or read held-out tasks.
