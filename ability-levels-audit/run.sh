#!/usr/bin/env bash
# Fetch the authors' release at a fixed commit and check it against the paper.
set -euo pipefail
cd "$(dirname "$0")"
REPO=https://github.com/bydeng01/ability-levels-audit
COMMIT=6f966d0f14752f659a08ee601fb532c231c99f34
command -v python3.12 >/dev/null || { echo "This needs Python 3.12 (or use the Dockerfile)."; exit 1; }
start=$(date +%s)

git init -q work
if ! git -C work cat-file -e "$COMMIT^{commit}" 2>/dev/null; then
  git -C work fetch -q --depth 1 "$REPO" "$COMMIT"
fi
git -C work checkout -q --force "$COMMIT"
[ "$(git -C work rev-parse HEAD)" = "$COMMIT" ]

[ -d venv ] || python3.12 -m venv venv
venv/bin/python -m pip install -q --disable-pip-version-check --only-binary :all: -r requirements.txt

venv/bin/python check.py work
echo
echo "$(venv/bin/python --version), $(nproc) CPUs, $(( $(date +%s) - start ))s in total"
