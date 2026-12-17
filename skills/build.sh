#!/usr/bin/env bash
# Packages a skill with a copy of the `parser` package into dist/<skill>.zip.
# Usage: skills/build.sh privatbank-income-ledger
set -euo pipefail
cd "$(dirname "$0")/.."
skill="${1:?skill name}"
stage="$(mktemp -d)"
cp -R "skills/$skill" "$stage/$skill"
rsync -a --exclude '__pycache__' parser/ "$stage/$skill/parser/"
cp LICENSE "$stage/$skill/LICENSE"
mkdir -p dist
rm -f "dist/$skill.zip"
(cd "$stage" && zip -qr - "$skill") > "dist/$skill.zip"
rm -rf "$stage"
echo "dist/$skill.zip"
