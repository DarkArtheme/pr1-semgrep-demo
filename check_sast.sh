#!/bin/bash
# 0 — допуск, 1 — совпадения ERROR, 2 — не удалось проверить проект.
set -u
report=${1:-sast_results.json}
semgrep scan --config auto --config custom_rules.yml --strict \
  --json --output "$report" app/ || exit 2
jq -e '(.errors|length)==0 and (.paths.scanned|length)>0 and
       (.results|type)=="array"' "$report" >/dev/null || exit 2
jq -r '.results[] | "[\(.extra.severity)] \(.check_id) \(.path):\(.start.line)"' "$report"
jq -r '"Total: \(.results|length)  ERROR: \([.results[]|select(.extra.severity=="ERROR")]|length)"' "$report"
if jq -e 'any(.results[]; .extra.severity=="ERROR")' "$report" >/dev/null; then
  exit 1
else
  rc=$?
  [ "$rc" = 1 ] || exit 2
fi
