#!/usr/bin/env bash
# Fetch the authors' release at a fixed commit, run their script, then mine.
set -euo pipefail
cd "$(dirname "$0")"
REPO=https://github.com/santiagorq2405/numina-hard-guess-benchmark
COMMIT=4bd0a8449e3a4ae52e14511ede594e891f3fb59f
start=$(date +%s)

git init -q work
if ! git -C work cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C work fetch -q --depth 1 "$REPO" "$COMMIT"
fi
git -C work checkout -q --force "$COMMIT"
[ "$(git -C work rev-parse HEAD)" = "$COMMIT" ]

echo "== Authors' script"
python3 -I work/reproduce_headline.py
echo
echo "== My check"
python3 -I check.py work
echo
echo "Python $(python3 -c 'import platform; print(platform.python_version())'), $(nproc) CPUs, $(( $(date +%s) - start ))s in total"
