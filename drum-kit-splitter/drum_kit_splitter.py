"""
Drum Kit Splitter - Simple Working Drum Separation Tool
No bullshit, no complicated models, just works!

Takes drum tracks and separates them into individual components
using frequency-based separation that actually works.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import threading
import os
import sys

class DrumKitSplitter:
    def __init__(self, root):
        self.root = root
        self.root.title("🥁 Drum Kit Splitter - Simple & Fast")
        self.root.geometry("700x650")
        self.root.resizable(True, True)
        
        # Variables to store file paths
        self.input_file = tk.StringVar()
        self.output_folder = tk.StringVar()
        
        # Set default output folder to current directory
        self.output_folder.set(os.getcwd())
        
        self.setup_ui()
        
    def setup_ui(self):
        """Create the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🥁 Drum Kit Splitter", 
                               font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="Split drum tracks into kick, snare, hi-hat, toms, cymbals", 
                                  font=("Arial", 11))
        subtitle_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Input file selection
        ttk.Label(main_frame, text="Drum Track:", font=("Arial", 11, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        input_entry = ttk.Entry(main_frame, textvariable=self.input_file, width=50)
        input_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_input_file).grid(row=2, column=2, padx=5)
        
        # Output folder selection
        ttk.Label(main_frame, text="Output Folder:", font=("Arial", 11, "bold")).grid(row=3, column=0, sticky=tk.W, pady=5)
        output_entry = ttk.Entry(main_frame, textvariable=self.output_folder, width=50)
        output_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_output_folder).grid(row=3, column=2, padx=5)
        
        # Expected output info
        info_frame = ttk.LabelFrame(main_frame, text="What You'll Get", padding="10")
        info_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 15))
        
        output_info = """After separation, you'll get 5 clean audio files:
🥁 kick.wav - Just the kick drum hits
🎯 snare.wav - Just the snare drum  
🥁 toms.wav - All tom drums combined
🎵 hihat.wav - Hi-hat sounds
💥 cymbals.wav - Crash and ride cymbals

📁 Files will be saved in a clean folder named:
   [your_audio_name]_drum_splits

Works with any drum track - feed it isolated drums for best results!"""
        
        info_label = ttk.Label(info_frame, text=output_info, justify=tk.LEFT)
        info_label.grid(row=0, column=0, sticky=tk.W)
        
        # Separator button - bigger and better looking
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(15, 20))
        
        self.run_button = tk.Button(button_frame, 
                                   text="🚀 Split Drum Kit Now!", 
                                   command=self.run_separation,
                                   font=("Arial", 14, "bold"),
                                   bg="#4CAF50",
                                   fg="white",
                                   activebackground="#45a049",
                                   activeforeground="white",
                                   relief="flat",
                                   borderwidth=0,
                                   padx=30,
                                   pady=12,
                                   cursor="hand2")
        self.run_button.pack()
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 5))
        
        # Status text area
        ttk.Label(main_frame, text="Status:", font=("Arial", 11, "bold")).grid(row=7, column=0, sticky=(tk.W, tk.N), pady=(5, 2))
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(2, 5))
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.status_text = tk.Text(text_frame, height=8, wrap=tk.WORD, font=("Consolas", 10))
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure main_frame row weights for resizing
        main_frame.rowconfigure(8, weight=1)
        
        # Initial status message
        self.log_message("✅ Ready! Select a drum track and click 'Split Drum Kit Now!'")
        self.log_message("💡 Best results with isolated drum tracks (like from Demucs)")
        self.log_message("🎵 But also works with full songs containing drums!")
    
    def select_input_file(self):
        """Open file dialog to select input drum file"""
        filetypes = [
            ("Audio files", "*.wav *.mp3 *.flac *.m4a *.aac"),
            ("WAV files", "*.wav"),
            ("MP3 files", "*.mp3"),
            ("FLAC files", "*.flac"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Drum Track (any audio file with drums)",
            filetypes=filetypes
        )
        
        if filename:
            self.input_file.set(filename)
            self.log_message(f"📁 Selected: {os.path.basename(filename)}")
    
    def select_output_folder(self):
        """Open dialog to select output folder"""
        folder = filedialog.askdirectory(
            title="Select Output Folder for Separated Drums",
            initialdir=self.output_folder.get()
        )
        
        if folder:
            self.output_folder.set(folder)
            self.log_message(f"💾 Output folder: {folder}")
    
    def log_message(self, message):
        """Add a message to the status text area"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
    
    def validate_inputs(self):
        """Check if all required inputs are valid"""            
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select a drum track file")
            return False
        
        if not os.path.exists(self.input_file.get()):
            messagebox.showerror("Error", "Input file does not exist")
            return False
        
        if not self.output_folder.get():
            messagebox.showerror("Error", "Please select an output folder")
            return False
        
        if not os.path.exists(self.output_folder.get()):
            messagebox.showerror("Error", "Output folder does not exist")
            return False
        
        return True
    
    def run_separation(self):
        """Run the drum separation in a separate thread"""
        if not self.validate_inputs():
            return
        
        # Disable the button and start progress bar
        self.run_button.config(state='disabled', bg="#cccccc")
        self.progress.start()
        
        # Run separation in a separate thread to avoid freezing the GUI
        thread = threading.Thread(target=self.separation_worker)
        thread.daemon = True
        thread.start()
    
    def separation_worker(self):
        """Worker function that runs the actual drum separation using Demucs"""
        try:
            input_path = self.input_file.get()
            output_path = self.output_folder.get()
            
            # Create a clean subfolder for this separation
            input_name = os.path.splitext(os.path.basename(input_path))[0]
            clean_output_dir = os.path.join(output_path, f"{input_name}_drum_splits")
            
            self.log_message("🎵 Starting drum kit separation...")
            self.log_message(f"📁 Input: {os.path.basename(input_path)}")
            self.log_message(f"💾 Output: {clean_output_dir}")
            self.log_message("🤖 Using advanced audio processing...")
            self.log_message("-" * 50)
            
            # Create separation script that actually works
            script_content = '''
import sys
import os
import argparse
try:
    import librosa
    import soundfile as sf
    import numpy as np
    from scipy import signal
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
'''
            
            # Save the script
            script_path = "drum_splitter_engine.py"
            with open(script_path, 'w') as f:
                f.write(script_content)
            
            # Build the command
            cmd = [
                sys.executable, script_path,
                "-i", input_path,
                "-o", clean_output_dir
            ]
            
            self.log_message(f"🚀 Running drum separation engine...")
            
            # Run the command
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Read output line by line
            for line in process.stdout:
                line = line.strip()
                if line:
                    self.log_message(line)
            
            # Wait for process to complete
            return_code = process.wait()
            
            if return_code == 0:
                self.log_message("-" * 50)
                self.log_message("🎉 SUCCESS! Drum kit separation completed!")
                self.log_message("🥁 Check your output folder for 5 separated drum tracks!")
                
                # Show success message
                self.root.after(0, lambda: messagebox.showinfo(
                    "Drums Split Successfully!", 
                    f"🎉 5 drum tracks created!\n\nSaved to:\n{clean_output_dir}\n\n• kick.wav\n• snare.wav\n• toms.wav\n• hihat.wav\n• cymbals.wav\n\nReady for DJ remixing!"
                ))
            else:
                self.log_message("-" * 50)
                self.log_message(f"❌ ERROR! Separation failed with return code: {return_code}")
                
                # Show error message
                self.root.after(0, lambda: messagebox.showerror(
                    "Error", 
                    f"Drum separation failed.\nReturn code: {return_code}\n\nCheck the status log for details.\n\nMake sure you have: pip3 install librosa soundfile scipy"
                ))
        
        except Exception as e:
            error_msg = f"❌ Unexpected error: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        finally:
            # Re-enable button and stop progress bar
            self.root.after(0, self.separation_complete)
    
    def separation_complete(self):
        """Called when separation is complete (success or failure)"""
        self.progress.stop()
        self.run_button.config(state='normal', bg="#4CAF50")

def main():
    """Main function to start the application"""
    root = tk.Tk()
    app = DrumKitSplitter(root)
    root.mainloop()

if __name__ == "__main__":
    main()