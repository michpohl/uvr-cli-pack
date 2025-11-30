#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MDX_VENV="${ROOT}/uvr-mdx-venv"
MDX_INFER="${ROOT}/uvr-mdx-infer"

if [[ ! -d "$MDX_INFER" ]]; then
  echo "Cloning uvr-mdx-infer..."
  git clone --depth 1 https://github.com/seanghay/uvr-mdx-infer "$MDX_INFER" || { echo "Failed to clone uvr-mdx-infer"; exit 1; }
fi

echo "Creating MDX venv at $MDX_VENV ..."
python3.11 -m venv "$MDX_VENV" || { echo "Failed to create MDX venv"; exit 1; }
source "$MDX_VENV/bin/activate"
pip install --upgrade pip || { echo "Failed to upgrade pip in MDX venv"; exit 1; }
pip install -r "$MDX_INFER/requirements.txt" || { echo "Failed to install MDX requirements"; exit 1; }
pip install 'numpy<2' || { echo "Failed to pin numpy<2 in MDX venv"; exit 1; }
echo "MDX venv ready at $MDX_VENV"
