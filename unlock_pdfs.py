import os

import pandas as pd
from pikepdf import Pdf  # Encryption is still imported, but we'll use None


def bulk_unlock_pdfs_pikepdf(excel_path, pdf_folder, output_folder):
    """
    Reads a CSV file mapping PDF filenames to passwords and decrypts them using pikepdf.
    """
    print(f"--- Starting PikePDF Decryption Process ---")

    # 1. Read the CSV file
    try:
        df = pd.read_csv(excel_path)
        print(f"Successfully read {len(df)} entries from the configuration file.")
    except Exception as e:
        print(f"ERROR reading configuration file: {e}")
        return

    # 2. Ensure the output folder exists
    os.makedirs(output_folder, exist_ok=True)

    decrypted_count = 0
    for index, row in df.iterrows():
        pdf_filename = str(row['PDF_File']).strip()
        password = str(row['Password']).strip()

        input_path = os.path.join(pdf_folder, pdf_filename)

        base_name, ext = os.path.splitext(pdf_filename)
        # Using a simpler output name for the final version
        output_filename = f"unlocked_{base_name}{ext}"
        output_path = os.path.join(output_folder, output_filename)

        print(f"\nProcessing: {pdf_filename}")
        print(f"  DEBUG: Using password '{password}' (Length: {len(password)})")

        if not os.path.exists(input_path):
            print(f"  SKIP: PDF file not found at: {input_path}")
            continue

        try:
            # Open PDF with the password. If successful, the object is created.
            pdf = Pdf.open(input_path, password=password)

            # If successful, remove encryption and save a new, unlocked copy
            # FIX: Use Python's 'None' keyword instead of Encryption.none()
            pdf.save(output_path, encryption=None)

            print(f"  SUCCESS: Decrypted and saved to {output_path}")
            decrypted_count += 1

        except Exception as e:
            # pikepdf raises exceptions if the password fails
            error_msg = str(e)
            if "Incorrect password" in error_msg or "password not provided" in error_msg:
                print(f"  FAILED: Password from CSV did not unlock file. (Password used: '{password}')")
            else:
                print(f"  CRITICAL ERROR during processing {pdf_filename}: {e}")

    print(f"\n--- Process Complete ---")
    print(f"Total files processed: {len(df)}")
    print(f"Total files successfully decrypted/copied: {decrypted_count}")


# --- Configuration ---
# IMPORTANT: Use the same paths as before
EXCEL_FILE_PATH = 'E:/PycharmProjects/Bulk_PDF_Unlocker/pdf_passwords.csv'
PDF_INPUT_FOLDER = 'E:/PycharmProjects/Bulk_PDF_Unlocker/Locked_PDFs'
PDF_OUTPUT_FOLDER = 'E:/PycharmProjects/Bulk_PDF_Unlocker/Unlocked_PDFs'

# Execute the function
bulk_unlock_pdfs_pikepdf(EXCEL_FILE_PATH, PDF_INPUT_FOLDER, PDF_OUTPUT_FOLDER)