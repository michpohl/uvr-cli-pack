#!/usr/bin/env bash
set -euo pipefail

# Root of this pack
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="${ROOT}/venv"
PYTHON="${VENV}/bin/python"
REPO_MODELS="${ROOT}/models/demucs"
DRUM_SPLITTER="${ROOT}/drum-kit-splitter/drum_splitter_engine.py"

postprocess_stems() {
  local stem_dir="$1"
  [[ -d "$stem_dir" ]] || return 0
  "$PYTHON" - <<'PY' "$stem_dir"
import soundfile as sf
import numpy as np
import sys
from pathlib import Path

stem_dir = Path(sys.argv[1])

def peak_norm(x, target_db=-1.0):
    peak = np.max(np.abs(x))
    if peak <= 0:
        return x
    target = 10 ** (target_db / 20)
    return x * (target / peak)

for wav in stem_dir.glob("*.wav"):
    data, sr = sf.read(wav)
    if data.ndim == 1:
        data = data[:, None]
    data = data - np.mean(data, axis=0, keepdims=True)  # remove DC
    data = peak_norm(data, -1.0)  # peak normalize to -1 dBFS
    sf.write(wav, data, sr)
PY
}

ffmpeg_dereverb() {
  local in_file="$1"
  local out_file="$2"
  ffmpeg -y -i "$in_file" -af "afftdn=nf=-28,areverse,afftdn=nf=-28,areverse" "$out_file" >/dev/null 2>&1
}

usage() {
  echo "Usage: $0 <input_audio_file> <output_root_dir>"
  exit 1
}

if [[ $# -ne 2 ]]; then
  usage
fi

INPUT="$1"
OUT_ROOT="$2"

if [[ ! -f "$INPUT" ]]; then
  echo "Input not found: $INPUT"
  exit 1
fi

mkdir -p "$OUT_ROOT"
BASE_NAME="$(basename "${INPUT%.*}")"
OUT_DIR="${OUT_ROOT%/}/${BASE_NAME}"
mkdir -p "$OUT_DIR"

# Detect best device: cuda > mps > cpu
DEVICE="$("$PYTHON" - <<'PY'
import torch
if torch.cuda.is_available():
    print("cuda")
elif torch.backends.mps.is_available():
    print("mps")
else:
    print("cpu")
PY
)"

options=(
  "Two-stem (vocals/backing) using mdx_extra_q (quality)"
  "Four-stem (vocals/drums/bass/other) using htdemucs_ft"
  "Six-stem (adds guitar/piano) using htdemucs_6s"
  "Serial chain: vocals (mdx_extra_q) -> instrumental refine (htdemucs_ft)"
  "Drums focus: drums stem only (htdemucs_6s, saves drums.wav)"
  "Drumsep (kick/snare/toms/cymbals) using inagoy/drumsep model"
  "De-reverb: two-stem with htdemucs_ft then FFmpeg afftdn on stems"
)

declare -a STEM_ARGS=()
MODEL=""
OVERLAP="0.35"
SHIFTS="2"

echo "Pick a separation recipe:"
select opt in "${options[@]}"; do
  case $REPLY in
    1)
      MODEL="mdx_extra_q"
      STEM_ARGS=(--two-stem vocals)
      OVERLAP="0.35"
      SHIFTS="2"
      break
      ;;
    2)
      MODEL="htdemucs_ft"
      STEM_ARGS=()
      OVERLAP="0.35"
      SHIFTS="2"
      break
      ;;
    3)
      MODEL="htdemucs_6s"
      STEM_ARGS=()
      OVERLAP="0.35"
      SHIFTS="2"
      break
      ;;
    4)
      MODEL="serial_chain"
      break
      ;;
    5)
      MODEL="drums_only"
      OVERLAP="0.35"
      SHIFTS="2"
      break
      ;;
    6)
      MODEL="drumsep"
      break
      ;;
    7)
      MODEL="dereverb"
      STEM_ARGS=(--two-stem vocals)
      OVERLAP="0.35"
      SHIFTS="2"
      break
      ;;
    *)
      echo "Enter a number 1-${#options[@]}."
      ;;
  esac
done

run_with_spinner() {
  local log_file
  log_file="$(mktemp)"
  "$@" > >(tee "$log_file") 2> >(tee -a "$log_file" >&2) &
  local pid=$!
  local spin='|/-\\'
  local i=0
  while kill -0 "$pid" >/dev/null 2>&1; do
    printf "\r[%c] processing..." "${spin:i++%${#spin}:1}"
    sleep 0.2
  done
  wait "$pid"
  local status=$?
  printf "\r"
  if [[ $status -ne 0 ]]; then
    echo "Command failed (see log $log_file)"
    exit $status
  fi
}

if [[ "$MODEL" == "serial_chain" ]]; then
  tmpdir="$(mktemp -d)"
  echo "Serial chain temp: $tmpdir"
  # Pass 1: vocals/backing with htdemucs_ft (two-stem)
  CMD1=(
    "$PYTHON" -m demucs.separate
    -n htdemucs_ft
    -d "$DEVICE"
    --repo "$REPO_MODELS"
    --two-stem vocals
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    "$INPUT"
    -o "$tmpdir"
  )
  echo "Device: $DEVICE"
  echo "Pass1 (vocals/instrumental): ${CMD1[*]}"
  run_with_spinner "${CMD1[@]}"
  inst_path="$tmpdir/htdemucs_ft/${BASE_NAME}/no_vocals.wav"
  voc_path="$tmpdir/htdemucs_ft/${BASE_NAME}/vocals.wav"
  if [[ ! -f "$inst_path" ]]; then
    echo "Could not find instrumental from pass1 at $inst_path"
    exit 1
  fi
  mkdir -p "$OUT_DIR/serial_chain"
  # Save pass1 vocals for reference
  if [[ -f "$voc_path" ]]; then
    cp "$voc_path" "$OUT_DIR/serial_chain/${BASE_NAME}_pass1_vocals.wav"
  fi
  # Pass 2: refine instrumental with htdemucs_ft
  CMD2=(
    "$PYTHON" -m demucs.separate
    -n htdemucs_ft
    -d "$DEVICE"
    --repo "$REPO_MODELS"
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    "$inst_path"
    -o "$OUT_DIR/serial_chain"
  )
  echo "Pass2 (instrumental refine): ${CMD2[*]}"
  run_with_spinner "${CMD2[@]}"
  echo "Done. Serial chain outputs in $OUT_DIR/serial_chain"
elif [[ "$MODEL" == "drums_only" ]]; then
  CMD=(
    "$PYTHON" -m demucs.separate
    -n htdemucs_6s
    -d "$DEVICE"
    --repo "$REPO_MODELS"
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    --two-stems drums
    "$INPUT"
    -o "$OUT_DIR"
  )
  echo "Device: $DEVICE"
  echo "Output directory: $OUT_DIR"
  echo "Running: ${CMD[*]}"
  run_with_spinner "${CMD[@]}"
  drums_path="$OUT_DIR/htdemucs_6s/${BASE_NAME}/drums.wav"
  if [[ -f "$drums_path" && -f "$DRUM_SPLITTER" ]]; then
    kit_out="$OUT_DIR/htdemucs_6s/${BASE_NAME}/drum_kit_split"
    mkdir -p "$kit_out"
    echo "Post-splitting drums into kit pieces..."
    run_with_spinner "$PYTHON" "$DRUM_SPLITTER" -i "$drums_path" -o "$kit_out"
    echo "Done. Kit pieces in $kit_out (kick/snare/toms/hihat/cymbals.wav)"
  else
    echo "Done. Drums stem should be in $drums_path"
  fi
elif [[ "$MODEL" == "drumsep" ]]; then
  drumsep_model="$ROOT/models/drumsep/49469ca8.th"
  if [[ ! -f "$drumsep_model" ]]; then
    echo "Drumsep model not found at $drumsep_model"
    exit 1
  fi
  CMD=(
    "$PYTHON" -m demucs.separate
    -n 49469ca8
    -d "$DEVICE"
    --repo "$ROOT/models/drumsep"
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    "$INPUT"
    -o "$OUT_DIR"
  )
  echo "Device: $DEVICE"
  echo "Output directory: $OUT_DIR"
  echo "Running: ${CMD[*]}"
  run_with_spinner "${CMD[@]}"
  stem_dir="$OUT_DIR/49469ca8/${BASE_NAME}"
  echo "Post-processing stems in $stem_dir (DC removal + peak norm)"
  postprocess_stems "$stem_dir"
  echo "Done. Drumsep stems (kick/snare/toms/cymbals) in $stem_dir"
elif [[ "$MODEL" == "dereverb" ]]; then
  CMD=(
    "$PYTHON" -m demucs.separate
    -n htdemucs_ft
    -d "$DEVICE"
    --repo "$REPO_MODELS"
    --two-stem vocals
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    "$INPUT"
    -o "$OUT_DIR"
  )
  echo "Device: $DEVICE"
  echo "Output directory: $OUT_DIR"
  echo "Running: ${CMD[*]}"
  run_with_spinner "${CMD[@]}"
  stem_dir="$OUT_DIR/htdemucs_ft/${BASE_NAME}"
  voc="$stem_dir/vocals.wav"
  inst="$stem_dir/no_vocals.wav"
  if [[ -f "$voc" ]]; then
    ffmpeg_dereverb "$voc" "$stem_dir/vocals_dereverb.wav"
  fi
  if [[ -f "$inst" ]]; then
    ffmpeg_dereverb "$inst" "$stem_dir/no_vocals_dereverb.wav"
  fi
  postprocess_stems "$stem_dir"
  echo "Done. De-reverbed stems in $stem_dir (vocals_dereverb.wav/no_vocals_dereverb.wav)"
else
  CMD=(
    "$PYTHON" -m demucs.separate
    -n "$MODEL"
    -d "$DEVICE"
    --repo "$REPO_MODELS"
    --overlap "$OVERLAP"
    --shifts "$SHIFTS"
    ${STEM_ARGS[@]+"${STEM_ARGS[@]}"}
    "$INPUT"
    -o "$OUT_DIR"
  )

  echo "Device: $DEVICE"
  echo "Output directory: $OUT_DIR"
  echo "Running: ${CMD[*]}"
  run_with_spinner "${CMD[@]}"
  if [[ "$MODEL" == "htdemucs_ft" || "$MODEL" == "htdemucs_6s" ]]; then
    stem_dir="$OUT_DIR/$MODEL/${BASE_NAME}"
    echo "Post-processing stems in $stem_dir (DC removal + peak norm)"
    postprocess_stems "$stem_dir"
  fi
  echo "Done. Stems are in $OUT_DIR"
fi
