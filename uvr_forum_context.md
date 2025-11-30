# UVR forum notes (AudioSEX thread “UVR: The Question. The Journey!”)

Source: https://audiosex.pro/threads/uvr-ultimate-vocal-remover-the-question-the-journey.80898/ (scraped Nov 2025).

## Core takeaways
- Ensemble mode in UVR is parallel, not serial. Multiple selected models each run on the source and their outputs are blended (per the ensemble algorithm). That’s why you get multiple saved stems; UVR is not chaining models.
- To chain models (A → B → C) you must run multiple passes manually: take the output stem from pass 1 as the input to pass 2, etc. UVR has no built-in serial pipeline.
- Common serial workflow for vocal refinement/backing separation:
  1) Run MDX vocal model to extract all vocals (lead + backing), e.g., `UVR-MDX-NET-Karaoke` or HQ5. Save vocals (and optional instrumental).
  2) Run a VR vocal cleaner on the extracted vocal to split lead vs backing, e.g., `5_HP-Karaoke-UVR` (VR Architecture) with aggression around 5. Lead lives in the “vocals” output; backing sits in the “instrumental” of that pass.
  3) (Optional) Run an instrumental-focused MDX (Inst Main or Inst HQ 5) on the instrumental from step 1 to reduce vocal bleed.
  4) Recombine in a DAW if needed; you can phase-cancel the refined vocal against the original mix to improve instrumental cleanliness.
- If you just want a single high-quality stem, stop at the last pass; disable “save individual model outputs” to avoid clutter when using ensemble.
- Charts circulating in the community often mix ensemble and serial ideas; read them carefully. When they show multiple models with “Max Spec / Average,” that’s ensemble; when they say “run X then Y,” that’s serial.
- Suggested model pairings from the thread:
  - MDX Karaoke/HQ5 → VR5_HP-Karaoke for cleaner lead vocals/backing split.
  - MDX Inst Main/HQ5 on instrumentals to reduce vocal remnants.
- Settings notes:
  - Keep overlap reasonable; tweak aggression/denoise for VR models.
  - Use vocals-only export for the handoff to the next pass when refining vocals.
- Output hygiene: uncheck “save each model” unless you need per-model stems; export only the stem you plan to feed forward to cut down on files.

## Implications for CLI automation
- Provide a serial runner option: allow specifying an ordered list of models, piping the output stem from one pass into the next.
- Offer presets for the common chain above (MDX vocal → VR lead-cleaner → MDX instrumental), with a toggle for saving intermediates.
- Make ensemble optional and clearly labeled “parallel blend,” to avoid the expectation of serial refinement.
- Add a “vocals-only handoff” flag when running serial chains to skip unnecessary instrumental renders between passes.

## Current local setup (Nov 2025)
- Pack root: `uvr-cli-pack` with main venv + Demucs models + scripts; separate MDX venv for Reverb HQ via `uvr-mdx-infer`.
- Runner `run_uvr.sh` options:
  1) mdx_extra_q two-stem (vocals/backing).
  2) htdemucs_ft four-stem (vocals/drums/bass/other) with DC removal + peak-normalize on outputs.
  3) htdemucs_6s six-stem (adds guitar/piano) with post-processing; drums-only + kit split supported elsewhere.
  4) Serial chain: htdemucs_ft two-stem vocals/backing → htdemucs_ft on instrumental; saves pass1 vocals and refined stems.
  5) Drums focus: htdemucs_6s two-stem drums/no_drums, then rule-based `drum_splitter_engine.py` to split drums into kick/snare/toms/hihat/cymbals.
  6) Drumsep model (inagoy/drumsep, model id 49469ca8) for kick/snare/toms/cymbals; outputs normalized.
  7) De-reverb: runs Reverb_HQ_By_FoxJoy.onnx via `uvr-mdx-infer` in the MDX venv on isolated tracks; requires UVR app model; post-processed.
- Models on disk:
  - Demucs weights in `models/demucs` (htdemucs_ft/6s + checkpoints).
  - Drumsep model in `models/drumsep/49469ca8.th`.
  - UVR app model Reverb_HQ_By_FoxJoy.onnx at `/Applications/Ultimate Vocal Remover.app/...` used by option 7; VR DeEcho not wired (no headless runner).
- Post-processing: DC removal + peak-normalize to -1 dBFS applied to Demucs (options 2/3/6) and drumsep outputs; drum kit splitter adds frequency-mask kit pieces after drums isolation.

## Known limitations / next steps
- VR DeEcho not wired (app bundle lacks a headless VR runner). Option 7 only runs Reverb_HQ MDX.
- Drum kit per-piece using drumsep is a single model; quality TBD vs rule-based splitter. Could expose a switch to choose between drumsep and rule-based kit split.
- Serial chain currently Demucs-only; to mirror forum workflow (MDX→VR→MDX), add MDX/VR CLI entry and implement chained passes with optional per-pass saves.
