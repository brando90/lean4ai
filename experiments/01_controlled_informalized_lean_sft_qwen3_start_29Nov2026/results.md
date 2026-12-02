# Wave 1 results

**Date:** filled by `analyze.py` from `eval_summary.json`.

**TLDR:** Every accuracy below is a benchmark score. No Lean check. No differential testing.

| Arm | Seed | MATH-500 | GSM8K |
|---|---|---|---|
| base | none | 168/500 = 0.3360 Wilson95 [0.2960, 0.3785] | 1062/1319 = 0.8052 Wilson95 [0.7829, 0.8256] |
| lean_unfiltered | 42 | 133/500 = 0.2660 Wilson95 [0.2292, 0.3064] | 1038/1319 = 0.7870 Wilson95 [0.7640, 0.8082] |
| lean_unfiltered | 43 | 135/500 = 0.2700 Wilson95 [0.2329, 0.3106] | 1030/1319 = 0.7809 Wilson95 [0.7578, 0.8024] |
| lean_unfiltered | 44 | 144/500 = 0.2880 Wilson95 [0.2500, 0.3292] | 1021/1319 = 0.7741 Wilson95 [0.7507, 0.7958] |
| nl_math_control | 42 | 320/500 = 0.6400 Wilson95 [0.5970, 0.6809] | 1160/1319 = 0.8795 Wilson95 [0.8608, 0.8959] |
| nl_math_control | 43 | 313/500 = 0.6260 Wilson95 [0.5828, 0.6673] | 1168/1319 = 0.8855 Wilson95 [0.8672, 0.9016] |
| nl_math_control | 44 | 322/500 = 0.6440 Wilson95 [0.6011, 0.6847] | 1184/1319 = 0.8976 Wilson95 [0.8801, 0.9129] |

## Paired contrasts

### MATH-500
- lean_unfiltered - nl_math_control: mean -0.362000, t=-60.333333333333385, two-sided p=0.00027460373673708236, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: True
- lean_unfiltered - base: mean -0.061333, t=-9.065029359111515, two-sided p=0.011951464892641464, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: False
- nl_math_control - base: mean 0.300667, t=55.0984194046936, two-sided p=0.00032923591136152226, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: True

### GSM8K
- lean_unfiltered - nl_math_control: mean -0.106899, t=-11.818593694203408, two-sided p=0.007083287715549655, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: True
- lean_unfiltered - base: mean -0.024514, t=-6.584789063030631, two-sided p=0.022294649855225297, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: False
- nl_math_control - base: mean 0.082386, t=15.40205227512602, two-sided p=0.004188970054995132, primary Bonferroni p<0.025: True, six-test Bonferroni p<0.008333: True

## Decision

Preregistered H1 gate (both benchmarks, primary contrast, p < 0.025 and mean > 0): H1 not supported.
