#!/usr/bin/env bash
set -euo pipefail

# Download drumsep model (kick/snare/toms/cymbals) into models/drumsep/
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/models/drumsep"
MODEL_PATH="$ROOT/models/drumsep/49469ca8.th"

if [[ -f "$MODEL_PATH" ]]; then
  echo "Drumsep model already exists: $MODEL_PATH"
  exit 0
fi

if ! command -v gdown >/dev/null 2>&1; then
  echo "gdown not found. Install with: pip install gdown"
  exit 1
fi

echo "Downloading drumsep model to $MODEL_PATH ..."
gdown "https://drive.google.com/uc?id=1-Dm666ScPkg8Gt2-lK3Ua0xOudWHZBGC" -O "$MODEL_PATH"
echo "Done."
