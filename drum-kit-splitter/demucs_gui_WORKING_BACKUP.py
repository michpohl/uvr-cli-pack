"""
Demucs GUI - Audio Source Separation Tool + Drum Kit Separator
A simple Mac/Windows GUI for running Demucs with drum kit separation

Created for DJ Dais to separate drum stems using custom models
without needing command line knowledge.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import threading
import os
import sys
from pathlib import Path

class DemucsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Demucs Audio Separator + Drum Kit Separator")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Variables to store file paths
        self.input_file = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.drum_file = tk.StringVar()
        self.drum_output_folder = tk.StringVar()
        
        # Set default output folder to current directory
        self.output_folder.set(os.getcwd())
        self.drum_output_folder.set(os.getcwd())
        
        # Check if model folder exists
        self.model_folder = self.find_model_folder()
        
        self.setup_ui()
        
    def find_model_folder(self):
        """Find the model folder - check multiple possible locations"""
        possible_locations = [
            "model",  # Same directory as the script
            "./model",  # Explicit relative path
            os.path.join(os.path.dirname(sys.executable), "model"),  # Next to .exe
            os.path.join(os.path.dirname(__file__), "model"),  # Next to .py file
        ]
        
        for location in possible_locations:
            if os.path.exists(location) and os.path.isdir(location):
                return os.path.abspath(location)
        
        return None
    
    def setup_ui(self):
        """Create the user interface"""
        # Main frame with scrollable area
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Demucs Audio Separator + Drum Kit Separator", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Model status
        model_status = "✅ Custom model found" if self.model_folder else "❌ Model folder not found"
        model_label = ttk.Label(main_frame, text=f"Model Status: {model_status}")
        model_label.grid(row=1, column=0, columnspan=3, pady=(0, 10))
        
        if not self.model_folder:
            warning_label = ttk.Label(main_frame, 
                                    text="⚠️ Place your 'model' folder in the same directory as this app",
                                    foreground="red")
            warning_label.grid(row=2, column=0, columnspan=3, pady=(0, 10))
        
        # SECTION 1: SONG SEPARATION
        separator1 = ttk.Separator(main_frame, orient='horizontal')
        separator1.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        section1_title = ttk.Label(main_frame, text="🎵 STEP 1: Song Separation (Drums, Bass, Vocals, Other)", 
                                  font=("Arial", 12, "bold"))
        section1_title.grid(row=4, column=0, columnspan=3, pady=(0, 10))
        
        # Input file selection
        ttk.Label(main_frame, text="Audio File:").grid(row=5, column=0, sticky=tk.W, pady=5)
        input_entry = ttk.Entry(main_frame, textvariable=self.input_file, width=50)
        input_entry.grid(row=5, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_input_file).grid(row=5, column=2, padx=5)
        
        # Output folder selection
        ttk.Label(main_frame, text="Output Folder:").grid(row=6, column=0, sticky=tk.W, pady=5)
        output_entry = ttk.Entry(main_frame, textvariable=self.output_folder, width=50)
        output_entry.grid(row=6, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_output_folder).grid(row=6, column=2, padx=5)
        
        # Separator button
        self.run_button = ttk.Button(main_frame, text="🎵 Run Song Separation", 
                                   command=self.run_separation)
        self.run_button.grid(row=7, column=0, columnspan=3, pady=20)
        
        # SECTION 2: DRUM KIT SEPARATION
        separator2 = ttk.Separator(main_frame, orient='horizontal')
        separator2.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        section2_title = ttk.Label(main_frame, text="🥁 STEP 2: Drum Kit Separation (Kick, Snare, Cymbals, Toms)", 
                                  font=("Arial", 12, "bold"))
        section2_title.grid(row=9, column=0, columnspan=3, pady=(0, 10))
        
        # Drum file selection
        ttk.Label(main_frame, text="Drum Track:").grid(row=10, column=0, sticky=tk.W, pady=5)
        drum_entry = ttk.Entry(main_frame, textvariable=self.drum_file, width=50)
        drum_entry.grid(row=10, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_drum_file).grid(row=10, column=2, padx=5)
        
        # Drum output folder selection
        ttk.Label(main_frame, text="Drum Output:").grid(row=11, column=0, sticky=tk.W, pady=5)
        drum_output_entry = ttk.Entry(main_frame, textvariable=self.drum_output_folder, width=50)
        drum_output_entry.grid(row=11, column=1, sticky=(tk.W, tk.E), padx=5)
        ttk.Button(main_frame, text="Browse", 
                  command=self.select_drum_output_folder).grid(row=11, column=2, padx=5)
        
        # Drum separator button
        self.drum_button = ttk.Button(main_frame, text="🥁 Run Drum Kit Separation", 
                                    command=self.run_drum_separation)
        self.drum_button.grid(row=12, column=0, columnspan=3, pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=13, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Status text area
        ttk.Label(main_frame, text="Status:").grid(row=14, column=0, sticky=(tk.W, tk.N), pady=5)
        
        # Create text widget with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=15, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.status_text = tk.Text(text_frame, height=8, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        self.status_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure main_frame row weights for resizing
        main_frame.rowconfigure(15, weight=1)
        
        # Initial status message
        self.log_message("Ready! Step 1: Separate a song into drums, bass, vocals, other")
        self.log_message("Step 2: Take the drum track and separate into kick, snare, cymbals, toms")
        
        if self.model_folder:
            self.log_message(f"Using model from: {self.model_folder}")
        else:
            self.log_message("⚠️ WARNING: Model folder not found! Using default Demucs model.")
    
    def select_input_file(self):
        """Open file dialog to select input audio file"""
        filetypes = [
            ("Audio files", "*.wav *.mp3 *.flac *.m4a *.aac"),
            ("WAV files", "*.wav"),
            ("MP3 files", "*.mp3"),
            ("FLAC files", "*.flac"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=filetypes
        )
        
        if filename:
            self.input_file.set(filename)
            self.log_message(f"Selected input file: {os.path.basename(filename)}")
    
    def select_output_folder(self):
        """Open dialog to select output folder"""
        folder = filedialog.askdirectory(
            title="Select Output Folder",
            initialdir=self.output_folder.get()
        )
        
        if folder:
            self.output_folder.set(folder)
            self.log_message(f"Output folder set to: {folder}")
    
    def select_drum_file(self):
        """Open file dialog to select drum track file"""
        filetypes = [
            ("Audio files", "*.wav *.mp3 *.flac *.m4a *.aac"),
            ("WAV files", "*.wav"),
            ("MP3 files", "*.mp3"),
            ("FLAC files", "*.flac"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Drum Track (from Step 1)",
            filetypes=filetypes
        )
        
        if filename:
            self.drum_file.set(filename)
            self.log_message(f"Selected drum track: {os.path.basename(filename)}")
    
    def select_drum_output_folder(self):
        """Open dialog to select drum output folder"""
        folder = filedialog.askdirectory(
            title="Select Drum Output Folder",
            initialdir=self.drum_output_folder.get()
        )
        
        if folder:
            self.drum_output_folder.set(folder)
            self.log_message(f"Drum output folder set to: {folder}")
    
    def log_message(self, message):
        """Add a message to the status text area"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
    
    def validate_inputs(self):
        """Check if all required inputs are valid"""
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select an input audio file")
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
    
    def validate_drum_inputs(self):
        """Check if all required drum inputs are valid"""
        if not self.drum_file.get():
            messagebox.showerror("Error", "Please select a drum track file")
            return False
        
        if not os.path.exists(self.drum_file.get()):
            messagebox.showerror("Error", "Drum file does not exist")
            return False
        
        if not self.drum_output_folder.get():
            messagebox.showerror("Error", "Please select a drum output folder")
            return False
        
        if not os.path.exists(self.drum_output_folder.get()):
            messagebox.showerror("Error", "Drum output folder does not exist")
            return False
        
        return True
    
    def run_separation(self):
        """Run the Demucs separation in a separate thread"""
        if not self.validate_inputs():
            return
        
        # Disable the button and start progress bar
        self.run_button.config(state='disabled')
        self.progress.start()
        
        # Run separation in a separate thread to avoid freezing the GUI
        thread = threading.Thread(target=self.separation_worker)
        thread.daemon = True
        thread.start()
    
    def run_drum_separation(self):
        """Run the drum kit separation in a separate thread"""
        if not self.validate_drum_inputs():
            return
        
        # Disable the button and start progress bar
        self.drum_button.config(state='disabled')
        self.progress.start()
        
        # Run drum separation in a separate thread to avoid freezing the GUI
        thread = threading.Thread(target=self.drum_separation_worker)
        thread.daemon = True
        thread.start()
    
    def separation_worker(self):
        """Worker function that runs the actual Demucs command"""
        try:
            input_path = self.input_file.get()
            output_path = self.output_folder.get()
            
            self.log_message("🎵 Starting song separation...")
            self.log_message(f"Input: {os.path.basename(input_path)}")
            self.log_message(f"Output: {output_path}")
            self.log_message(f"Model: {self.model_folder}")
            self.log_message("-" * 50)
            
            # Build the Demucs command
            cmd = [
                "demucs",
                "-o", output_path,
                input_path
            ]
            
            self.log_message(f"Running command: {' '.join(cmd)}")
            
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
                self.log_message("✅ SUCCESS! Song separation completed!")
                self.log_message(f"Check the output folder: {output_path}")
                self.log_message("🥁 Next: Use the drum track for Step 2 - Drum Kit Separation!")
                
                # Show success message
                self.root.after(0, lambda: messagebox.showinfo(
                    "Success", 
                    f"Song separation completed successfully!\n\nOutput saved to:\n{output_path}\n\nNow use the drum track for Step 2!"
                ))
            else:
                self.log_message("-" * 50)
                self.log_message(f"❌ ERROR! Process failed with return code: {return_code}")
                
                # Show error message
                self.root.after(0, lambda: messagebox.showerror(
                    "Error", 
                    f"Demucs failed with return code: {return_code}\n\nCheck the status log for details."
                ))
        
        except FileNotFoundError:
            error_msg = ("❌ ERROR: Demucs not found!\n\n"
                        "Make sure Demucs is installed with:\n"
                        "pip3 install demucs\n\n"
                        "Or ensure this .exe includes all dependencies.")
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        except Exception as e:
            error_msg = f"❌ Unexpected error: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        finally:
            # Re-enable button and stop progress bar
            self.root.after(0, self.separation_complete)
    
    def drum_separation_worker(self):
        """Worker function that runs the drum kit separation"""
        try:
            input_path = self.drum_file.get()
            output_path = self.drum_output_folder.get()
            
            self.log_message("🥁 Starting drum kit separation...")
            self.log_message(f"Drum Input: {os.path.basename(input_path)}")
            self.log_message(f"Drum Output: {output_path}")
            self.log_message("-" * 50)
            
            # TODO: Implement actual drum separation here
            # For now, we'll create a placeholder
            self.log_message("⚠️ PLACEHOLDER: Drum kit separation not yet implemented!")
            self.log_message("This is where we'll add the drum separation model...")
            self.log_message("Expected output: kick.wav, snare.wav, cymbals.wav, toms.wav")
            
            # Simulate processing time
            import time
            time.sleep(2)
            
            self.log_message("-" * 50)
            self.log_message("🔧 Ready to implement drum separation model!")
            self.log_message("Next step: Add drum separation algorithm")
            
            # Show placeholder message
            self.root.after(0, lambda: messagebox.showinfo(
                "Placeholder", 
                f"Drum kit separation interface ready!\n\nNext: We'll implement the actual drum separation model.\n\nSelected file: {os.path.basename(input_path)}"
            ))
        
        except Exception as e:
            error_msg = f"❌ Unexpected error: {str(e)}"
            self.log_message(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        finally:
            # Re-enable button and stop progress bar
            self.root.after(0, self.drum_separation_complete)
    
    def separation_complete(self):
        """Called when separation is complete (success or failure)"""
        self.progress.stop()
        self.run_button.config(state='normal')
    
    def drum_separation_complete(self):
        """Called when drum separation is complete (success or failure)"""
        self.progress.stop()
        self.drum_button.config(state='normal')

def main():
    """Main function to start the application"""
    # Create the main window
    root = tk.Tk()
    
    # Create the application
    app = DemucsGUI(root)
    
    # Start the GUI event loop
    root.mainloop()

if __name__ == "__main__":
    main()