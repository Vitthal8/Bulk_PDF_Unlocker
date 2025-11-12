import tkinter as tk
from tkinter import filedialog, ttk
import pandas as pd
from pikepdf import Pdf
import os
import threading


class PDFUnlockerApp:
    def __init__(self, master):
        # Configuration for the main window
        self.master = master
        master.title("Bulk PDF Unlocker (PikePDF Engine)")
        master.geometry("800x600")
        master.configure(bg="#f4f7f9")

        # Configuration variables
        self.csv_path = tk.StringVar(value='E:/PycharmProjects/Bulk_PDF_Unlocker/pdf_passwords.csv')
        self.input_dir = tk.StringVar(value='E:/PycharmProjects/Bulk_PDF_Unlocker/Locked_PDFs')
        self.output_dir = tk.StringVar(value='E:/PycharmProjects/Bulk_PDF_Unlocker/Unlocked_PDFs')

        # UI Styling (ttk for modern look)
        style = ttk.Style()
        style.configure('TFrame', background='#f4f7f9')
        style.configure('TLabel', background='#f4f7f9', foreground='#333333', font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10, 'bold'), padding=6)
        style.map('Unlock.TButton', background=[('active', '#005fcc'), ('!disabled', '#007bff')])

        self.create_widgets()

    def create_widgets(self):
        # --- Frame for Inputs ---
        input_frame = ttk.Frame(self.master, padding="15")
        input_frame.pack(pady=10, padx=20, fill='x')

        # CSV File Path Input
        ttk.Label(input_frame, text="1. Passwords CSV File:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.csv_path, width=70).grid(row=0, column=1, padx=10)
        ttk.Button(input_frame, text="Browse", command=self.select_csv).grid(row=0, column=2)

        # Input Directory Input
        ttk.Label(input_frame, text="2. Locked PDFs Folder:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.input_dir, width=70).grid(row=1, column=1, padx=10)
        ttk.Button(input_frame, text="Browse", command=lambda: self.select_directory(self.input_dir)).grid(row=1,
                                                                                                           column=2)

        # Output Directory Input
        ttk.Label(input_frame, text="3. Output Folder (Unlocked):").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(input_frame, textvariable=self.output_dir, width=70).grid(row=2, column=1, padx=10)
        ttk.Button(input_frame, text="Browse", command=lambda: self.select_directory(self.output_dir)).grid(row=2,
                                                                                                            column=2)

        # --- Frame for Control and Progress ---
        control_frame = ttk.Frame(self.master, padding="0 15 0 0")
        control_frame.pack(pady=10, padx=20, fill='x')

        # Progress Bar
        self.progress = ttk.Progressbar(control_frame, orient="horizontal", length=500, mode="determinate")
        self.progress.pack(pady=5, padx=10, side='left', fill='x', expand=True)

        # Unlock Button (Styled with a custom map)
        self.unlock_button = ttk.Button(control_frame, text="START BULK UNLOCK", style='Unlock.TButton',
                                        command=self.start_processing_thread)
        self.unlock_button.pack(padx=10, side='right')

        # Status Label
        self.status_label = ttk.Label(self.master, text="Ready. Configure paths and click START.",
                                      font=('Arial', 10, 'italic'), foreground='#007bff')
        self.status_label.pack(pady=5)

        # --- Frame for Log ---
        log_label = ttk.Label(self.master, text="Processing Log:", font=('Arial', 10, 'bold'))
        log_label.pack(pady=(10, 0), padx=20, anchor='w')

        log_frame = ttk.Frame(self.master, padding=5, relief=tk.GROOVE)
        log_frame.pack(pady=10, padx=20, fill='both', expand=True)

        self.log_text = tk.Text(log_frame, wrap=tk.WORD, height=15, bg="#ffffff", fg="#000000", font=('Courier New', 9))
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbar for the log
        log_scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=log_scrollbar.set)

    def log(self, message):
        """Appends a message to the log Text widget."""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)  # Auto-scroll to the bottom

    def select_csv(self):
        """Opens a file dialog to select the CSV file."""
        path = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if path:
            self.csv_path.set(path)
            self.log(f"CSV file selected: {path}")

    def select_directory(self, var):
        """Opens a directory dialog."""
        path = filedialog.askdirectory()
        if path:
            var.set(path)
            self.log(f"Directory selected: {path}")

    def start_processing_thread(self):
        """Starts the main processing function in a separate thread."""
        self.unlock_button.config(state=tk.DISABLED)
        self.status_label.config(text="Processing...")
        self.log_text.delete('1.0', tk.END)

        # Use threading to prevent the GUI from freezing during I/O operations
        processing_thread = threading.Thread(target=self.bulk_unlock_pdfs_pikepdf)
        processing_thread.start()

    def bulk_unlock_pdfs_pikepdf(self):
        """Core logic to read CSV and unlock PDFs using pikepdf."""
        excel_path = self.csv_path.get()
        pdf_folder = self.input_dir.get()
        output_folder = self.output_dir.get()

        self.log("--- Starting PikePDF Decryption Process ---")

        # 1. Read the CSV file
        try:
            df = pd.read_csv(excel_path)
            total_files = len(df)
            self.log(f"Successfully read {total_files} entries from the configuration file.")
        except Exception as e:
            self.log(f"ERROR reading configuration file: {e}")
            self.unlock_button.config(state=tk.NORMAL)
            self.status_label.config(text="ERROR: Check CSV file path/format.")
            return

        # 2. Ensure the output folder exists
        try:
            os.makedirs(output_folder, exist_ok=True)
        except Exception as e:
            self.log(f"ERROR creating output folder: {e}")
            self.unlock_button.config(state=tk.NORMAL)
            self.status_label.config(text="ERROR: Check output folder path.")
            return

        decrypted_count = 0
        self.progress['maximum'] = total_files

        # 3. Iterate through each row in the DataFrame
        for index, row in df.iterrows():
            # Update progress bar
            self.progress['value'] = index + 1
            self.master.update_idletasks()  # Force GUI update

            try:
                # Data extraction and path construction
                pdf_filename = str(row['PDF_File']).strip()
                password = str(row['Password']).strip()
                input_path = os.path.join(pdf_folder, pdf_filename)

                base_name, ext = os.path.splitext(pdf_filename)
                output_filename = f"unlocked_{base_name}{ext}"
                output_path = os.path.join(output_folder, output_filename)

                self.log(f"\nProcessing: {pdf_filename}")

                if not os.path.exists(input_path):
                    self.log(f"  SKIP: PDF file not found at: {input_path}")
                    continue

                # Core Decryption Logic (PikePDF)
                pdf = Pdf.open(input_path, password=password)

                # If successful, remove encryption and save a new, unlocked copy
                # Using 'None' keyword to remove encryption.
                pdf.save(output_path, encryption=None)

                self.log(f"  SUCCESS: Decrypted and saved to {output_path}")
                decrypted_count += 1

            except Exception as e:
                error_msg = str(e)
                if "Incorrect password" in error_msg or "password not provided" in error_msg:
                    self.log(f"  FAILED: Password did not unlock file. (Password used: '{password}')")
                else:
                    self.log(f"  CRITICAL ERROR during processing {pdf_filename}: {e}")

        # 4. Final summary and reset
        self.progress['value'] = total_files  # Ensure bar is full
        self.log(f"\n--- Process Complete ---")
        self.log(f"Total files processed: {total_files}")
        self.log(f"Total files successfully decrypted/copied: {decrypted_count}")

        self.unlock_button.config(state=tk.NORMAL)
        self.status_label.config(text=f"DONE! {decrypted_count} files successfully unlocked.")


# Entry point for the application
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFUnlockerApp(root)
    root.mainloop()