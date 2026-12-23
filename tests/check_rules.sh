#!/bin/bash
set -eu
d=$(mktemp -d)
trap 'rm -f "$d/rules.py" "$d/rules.yml"; rmdir "$d"' EXIT
cp tests/rules.py "$d/rules.py"
cat custom_rules.yml > "$d/rules.yml"
tail -n +2 taint_rules.yml >> "$d/rules.yml"
semgrep scan --test "$d"
cp refined_rules.yml "$d/rules.yml"
cp tests/refined.py "$d/rules.py"
semgrep scan --test "$d"
