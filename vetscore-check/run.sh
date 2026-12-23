#!/usr/bin/env bash
# Fetch the authors' release at a fixed commit and run my checks on it.
set -euo pipefail
cd "$(dirname "$0")"
REPO=https://github.com/PrimVet/VetScore
COMMIT=4727f476f4d2974c62dc8cdb8877298717bd7873
start=$(date +%s)

git init -q work
if ! git -C work cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C work fetch -q --depth 1 "$REPO" "$COMMIT"
fi
git -C work checkout -q --force "$COMMIT"
[ "$(git -C work rev-parse HEAD)" = "$COMMIT" ]

python3 check.py work
echo
echo "Python $(python3 -c 'import platform; print(platform.python_version())'), $(nproc) CPUs, $(( $(date +%s) - start ))s in total"
