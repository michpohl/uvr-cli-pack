#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> Creating main venv (venv)..."
if [[ ! -d "$ROOT/venv" ]]; then
  python3.11 -m venv "$ROOT/venv"
fi
"$ROOT/venv/bin/pip" install --upgrade pip
"$ROOT/venv/bin/pip" install -r "$ROOT/requirements.txt"

echo "==> Downloading drumsep model..."
bash "$ROOT/scripts/setup_models.sh"

echo "==> Setting up MDX venv for Reverb_HQ..."
bash "$ROOT/scripts/setup_mdx_venv.sh"

echo "All set. Use ./run_uvr.sh <input> <output_root> and pick an option."
