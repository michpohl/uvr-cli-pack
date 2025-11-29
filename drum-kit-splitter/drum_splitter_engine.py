
import sys
import os
import argparse
try:
    import librosa
    import soundfile as sf
    import numpy as np
    from scipy import signal
    # Compat for newer NumPy where np.float/np.complex are removed
    if not hasattr(np, "float"):
        np.float = float  # type: ignore
    if not hasattr(np, "complex"):
        np.complex = complex  # type: ignore
except ImportError as e:
    print(f"Missing required package: {e}")
    print("Install with: pip3 install librosa soundfile numpy scipy")
    sys.exit(1)

def separate_drums(input_file, output_dir):
    """Drum separation using frequency-based filtering"""
    print(f"🎵 Loading audio: {input_file}")
    
    # Load audio
    try:
        audio, sr = librosa.load(input_file, sr=44100, mono=True)
        print(f"✅ Loaded audio: {len(audio)/sr:.2f} seconds at {sr}Hz")
    except Exception as e:
        print(f"❌ Error loading audio: {e}")
        return
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 Output directory: {output_dir}")
    
    # Get the STFT
    stft = librosa.stft(audio, hop_length=512, n_fft=2048)
    magnitude = np.abs(stft)
    phase = np.angle(stft)
    
    # Get frequency bins
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    
    print("🔊 Creating frequency-based separations...")
    
    # Create masks for different drum components
    
    # 1. KICK DRUM (20-120 Hz + some mids)
    kick_mask = np.zeros_like(magnitude)
    kick_mask[(freqs >= 20) & (freqs <= 120)] = 1.0
    kick_mask[(freqs >= 60) & (freqs <= 250)] += 0.3  # Some punch
    kick_mask = np.clip(kick_mask, 0, 1)
    kick_separated = librosa.istft(magnitude * kick_mask * np.exp(1j * phase))
    
    # 2. SNARE DRUM (150-4000 Hz, emphasis on 200-400 and 2-4kHz)
    snare_mask = np.zeros_like(magnitude)
    snare_mask[(freqs >= 150) & (freqs <= 4000)] = 0.5
    snare_mask[(freqs >= 200) & (freqs <= 400)] = 1.0  # Fundamental
    snare_mask[(freqs >= 2000) & (freqs <= 4000)] = 1.0  # Snap
    snare_separated = librosa.istft(magnitude * snare_mask * np.exp(1j * phase))
    
    # 3. TOMS (60-300 Hz, avoid kick range)
    toms_mask = np.zeros_like(magnitude)
    toms_mask[(freqs >= 80) & (freqs <= 300)] = 1.0
    toms_mask[(freqs >= 20) & (freqs <= 60)] = 0.2  # Reduce kick bleed
    toms_separated = librosa.istft(magnitude * toms_mask * np.exp(1j * phase))
    
    # 4. HI-HAT (5000-20000 Hz)
    hihat_mask = np.zeros_like(magnitude)
    hihat_mask[(freqs >= 5000) & (freqs <= 20000)] = 1.0
    hihat_mask[(freqs >= 8000) & (freqs <= 15000)] *= 1.2  # Emphasis
    hihat_mask = np.clip(hihat_mask, 0, 1)
    hihat_separated = librosa.istft(magnitude * hihat_mask * np.exp(1j * phase))
    
    # 5. CYMBALS (3000-20000 Hz, broader than hihat)
    cymbals_mask = np.zeros_like(magnitude)
    cymbals_mask[(freqs >= 3000) & (freqs <= 20000)] = 0.8
    cymbals_mask[(freqs >= 6000) & (freqs <= 12000)] = 1.0  # Crash range
    cymbals_separated = librosa.istft(magnitude * cymbals_mask * np.exp(1j * phase))
    
    print("💾 Saving separated tracks...")
    
    # Save all tracks
    sf.write(os.path.join(output_dir, "kick.wav"), kick_separated, sr)
    sf.write(os.path.join(output_dir, "snare.wav"), snare_separated, sr) 
    sf.write(os.path.join(output_dir, "toms.wav"), toms_separated, sr)
    sf.write(os.path.join(output_dir, "hihat.wav"), hihat_separated, sr)
    sf.write(os.path.join(output_dir, "cymbals.wav"), cymbals_separated, sr)
    
    print("✅ Drum separation complete!")
    print("📁 Created files:")
    print("   • kick.wav - Kick drum (20-250 Hz)")
    print("   • snare.wav - Snare drum (150-4000 Hz)")
    print("   • toms.wav - Tom drums (80-300 Hz)")
    print("   • hihat.wav - Hi-hat (5000-20000 Hz)")
    print("   • cymbals.wav - Cymbals (3000-20000 Hz)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Drum Kit Splitter")
    parser.add_argument("-i", "--input", required=True, help="Input drum track")
    parser.add_argument("-o", "--output", required=True, help="Output directory")
    args = parser.parse_args()
    
    print("🥁 Drum Kit Splitter - Frequency-based separation")
    print("=" * 50)
    separate_drums(args.input, args.output)
    print("=" * 50)
    print("🎉 Done! Check your output folder for the separated tracks!")
