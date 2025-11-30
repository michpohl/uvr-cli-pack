#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MDX_VENV="${ROOT}/uvr-mdx-venv"
MDX_INFER="${ROOT}/uvr-mdx-infer"

if [[ ! -d "$MDX_INFER" ]]; then
  echo "uvr-mdx-infer repo not found at $MDX_INFER. Clone it first:"
  echo "  git clone https://github.com/seanghay/uvr-mdx-infer $MDX_INFER"
  exit 1
fi

python3.11 -m venv "$MDX_VENV"
source "$MDX_VENV/bin/activate"
pip install --upgrade pip
pip install -r "$MDX_INFER/requirements.txt"
pip install 'numpy<2'
echo "MDX venv ready at $MDX_VENV"
