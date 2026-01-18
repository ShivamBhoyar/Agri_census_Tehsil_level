import pandas as pd

def csv_to_excel_converter(csv_file_path, excel_file_path):
    """
    Reads a CSV file and converts it into an Excel (.xlsx) file.

    Args:
        csv_file_path (str): The path to the input CSV file.
        excel_file_path (str): The path for the output Excel file.
    """
    try:
        # 1. Read the CSV file into a pandas DataFrame
        df = pd.read_csv(csv_file_path)

        # 2. Write the DataFrame to an Excel file (creates a new file)
        # index=False prevents writing the pandas row numbers as a column
        df.to_excel(excel_file_path, index=False)

        print(f"✅ Successfully converted '{csv_file_path}' to '{excel_file_path}'")

    except FileNotFoundError:
        print(f"❌ Error: The file '{csv_file_path}' was not found.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")

# --- Configuration ---
# 1. Specify the name of your CSV file (must be in the same directory, or use the full path)
input_csv = 'tele_test.csv'

# 2. Specify the desired name for your Excel output file
output_excel = 'tele_test.xlsx'

# --- Run the conversion ---
csv_to_excel_converter(input_csv, output_excel)