#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

log() { echo "==> $*"; }
err() { echo "ERROR: $*" >&2; exit 1; }

# Main venv
log "Setting up main venv (venv)"
if [[ ! -d "$ROOT/venv" ]]; then
  python3.11 -m venv "$ROOT/venv" || err "Failed to create venv"
fi
"$ROOT/venv/bin/pip" install --upgrade pip >/dev/null || err "Failed to upgrade pip in venv"
"$ROOT/venv/bin/pip" install -r "$ROOT/requirements.txt" || err "Failed to install main requirements"
log "Main venv ready"

# Drumsep model
log "Downloading drumsep model (if needed)"
bash "$ROOT/scripts/setup_models.sh" || err "Failed to set up drumsep model"
log "Drumsep model ready"

# MDX venv and infer repo
log "Setting up MDX venv (uvr-mdx-venv) and uvr-mdx-infer"
bash "$ROOT/scripts/setup_mdx_venv.sh" || err "Failed to set up MDX venv"
log "MDX venv ready"

log "Setup complete. Use ./run_uvr.sh <input> <output_root> and pick an option."
