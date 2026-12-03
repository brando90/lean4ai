#!/bin/bash
# Run the rubric over every batch with one judge lane. Usage: run_judge.sh <codex_vals|claude_vals> <outdir> [batch glob]
set -u
LANE=$1; OUT=$2; GLOB=${3:-*}
cd "$(dirname "$0")"; mkdir -p "$OUT"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"
for f in batches/$GLOB.jsonl; do
  name=$(basename "$f" .jsonl); dest="$OUT/$name.jsonl"
  [ -s "$dest" ] && continue
  prompt="$(cat RUBRIC.md)

ITEMS (JSON Lines):
$(cat "$f")"
  for try in 1 2; do
    if [ "$LANE" = codex_vals ]; then
      CODEX_HOME=$HOME/.codex-vals timeout 900 codex exec --skip-git-repo-check -s read-only -o "$dest.tmp" "$prompt" > "$OUT/$name.log" 2>&1
    else
      CLAUDE_CONFIG_DIR=$HOME/.claude-vals timeout 900 claude -p "$prompt" > "$dest.tmp" 2> "$OUT/$name.log"
    fi
    n=$(grep -c '"id"' "$dest.tmp" 2>/dev/null || echo 0)
    want=$(wc -l < "$f")
    if [ "$n" -ge "$want" ]; then mv "$dest.tmp" "$dest"; echo "$(date) $name ok $n"; break; fi
    echo "$(date) $name try $try got $n/$want"
  done
done
echo "$(date) ALL DONE $LANE"
