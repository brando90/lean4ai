# Experiment 05 Pre-Launch Sanity Checks (`ml-training-recipe`, 12-25-2026)

| check | expected | observed | pass/fail/skip | evidence or reason for skipping |
|---|---|---|---|---|
| Data budget & lineage (`nl_1M`, `mix_2M`, `lean_clean_2M`) | Exact `1,000,000` / `2,000,000` / `2,000,000` tokens; source MD5s match Exp 04 `data_2M` | `nl_1M` `2,013` rows / `1,000,000` tok; `mix_2M` `5,410` rows (`3,397` Lean + `2,013` NL) / `2,000,000` tok; `lean_clean_2M` `6,818` rows / `2,000,000` tok; source MD5s match `511bea5e...` and `3fd043c4...` | pass | `results/manifest_exp05.json` |
| Tokenization & response-only loss masking | Prompt tokens masked (`-100`), response + EOS unmasked, `len(input_ids) == len(labels)` | `5/5` sampled rows verified on all 3 arms (`nl_1M`, `mix_2M`, `lean_clean_2M`) | pass | Pre-launch `encode_row` assertion on `mercury2` |
| Grader & stats unit tests (`sympy` installed) | All unit tests pass for `grader_v2.py`, `prepare_exp05_data.py`, `eval_mmlu.py`, `analyze_exp05.py` | `9/9` passed (`sympy 1.13.1` on `mercury2` & Sherlock; `uv --with sympy` on Mac) | pass | `tests/test_exp05.py` + Exp 04 `tests/test_grader_v2.py` |
| 2-step LoRA `--smoke` training & adapter reload | Loss finite and decreases; adapter saves & reloads cleanly for forward pass | Step 1 loss `0.4723`, Step 2 loss `0.255`, `grad_norm 0.57`, adapter reload forward pass OK | pass | `train_exp05.py --arm nl_1M --seed 42 --smoke` on `mercury2` GPU 9 (`SMOKE_TEST_PASSED`) |
| Exp 01 Sherlock manifest identity | Sherlock 8M SHA-256 matches Exp 03 rebuilt arms | Byte-identical SHA-256 on both `lean_unfiltered` (`58130256...`) and `nl_math_control` (`8ca19fd0...`) | pass | `results/exp01_sherlock_manifest_check.json` |
