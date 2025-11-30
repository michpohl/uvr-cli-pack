# UVR CLI Pack

Self-contained scripts to run Demucs-based stem splits, drum kit splits, and extras (drumsep model, de-reverb pass). Tested on macOS with Python 3.11, MPS/CPU.

## Quick start (one command)
```bash
git clone <this-repo-url> uvr-cli-pack
cd uvr-cli-pack
bash scripts/setup_all.sh
```

## Manual setup (if you prefer)
```bash
git clone <this-repo-url> uvr-cli-pack
cd uvr-cli-pack
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
bash scripts/setup_models.sh   # downloads drumsep model
# optional: set up MDX-only venv for Reverb_HQ (option 7)
git clone https://github.com/seanghay/uvr-mdx-infer uvr-mdx-infer
bash scripts/setup_mdx_venv.sh
```
Prereqs: `ffmpeg` on PATH; Python 3.11; macOS MPS or CPU (CUDA optional); internet to let Demucs download checkpoints on first run.

## Usage
```bash
./run_uvr.sh <input_audio_file> <output_root_dir>
```
You’ll be prompted to choose a recipe:
1) Two-stem (vocals/backing) using `mdx_extra_q` (Demucs)  
2) Four-stem (vocals/drums/bass/other) `htdemucs_ft` (with DC removal + peak normalize)  
3) Six-stem (adds guitar/piano) `htdemucs_6s` (post-processed)  
4) Serial chain: two-stem `htdemucs_ft` vocals/backing → `htdemucs_ft` on instrumental; saves pass1 vocals + refined stems  
5) Drums focus: `htdemucs_6s` drums/no_drums then rule-based kit split into kick/snare/toms/hihat/cymbals  
6) Drumsep model (inagoy/49469ca8) for kick/snare/toms/cymbals; post-processed  
7) De-reverb: for isolated tracks, runs Reverb_HQ ONNX via uvr-mdx-infer (MDX venv) and saves `<name>_dereverb.wav` (vocals stem); post-processed

Outputs go to `<output_root>/<input_basename>/...`.

## Notes
- Demucs checkpoints download to `~/.cache/torch/hub`; we also ship `models/demucs` for repo-local use.
- Drumsep model is fetched via `scripts/setup_models.sh` (stored in `models/drumsep/49469ca8.th`).
- The de-reverb option uses `uvr-mdx-infer` (Reverb_HQ) from a separate venv; VR DeEcho is not wired in (mac app bundle lacks a headless VR runner).
- To put the script on PATH: `ln -s /absolute/path/to/uvr-cli-pack/run_uvr.sh /usr/local/bin/uvr-run` (or add the repo root to your PATH).

## Models referenced
- `/Applications/Ultimate Vocal Remover.app/Contents/Resources/models/MDX_Net_Models/Reverb_HQ_By_FoxJoy.onnx` (present in app bundle, not currently driven by the CLI).
- `/Applications/Ultimate Vocal Remover.app/Contents/Resources/models/VR_Models/UVR-DeEcho-DeReverb.pth` (present in app bundle, not currently driven by the CLI).
- Demucs: `htdemucs_ft`, `htdemucs_6s` (downloaded automatically if missing).
- Drumsep: `49469ca8.th` (downloaded by setup script).

## Current limitations
- No UVR MDX/VR runner wired in; de-reverb uses FFmpeg afftdn only. Need a callable UVR inference script to drive Reverb-HQ + VR DeEcho.
- CUDA-only flows (from seanghay/uvr) not used; this pack targets MPS/CPU/Demucs.
