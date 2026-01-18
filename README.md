Agri_census_tehsil_level — Project README

Project overview
- Purpose: Central repository for agricultural data processing and conversion scripts used to standardize, analyze, and export crop-related datasets.
- Location: Workspace root contains data files, conversion scripts, utilities, and a local `chromedriver` for Selenium-based automation.

Quick start
- Install Python dependencies:

```bash
pip install -r requirements.txt
```

- Common commands:
  - Run quick checks: `python chtest.py` (if present)
  - Run the Telegram helper (if configured): `python telegram.py`

Files at repository root
- checkpoint.json: Project checkpoint / metadata file used by scripts or manual tracking.
- chtest.py: Small test/harness script used for quick checks (may be absent).
- crop_master_list.json: Master list of crop names/metadata used by scripts.
- requirements.txt: Python dependencies for the project (use this file with `pip install -r requirements.txt`).
- requ.txt: (If present) alternate requirements file — verify contents before use.
- tele_test.csv / tele_test.xlsx: Example CSV/XLSX used by Telegram/testing flows.
- telegram.py: Telegram integration helper (bot or message sender). Verify tokens and credentials before running.
- script.py: Miscellaneous or one-off script (inspect before running).

Folders
- chromedriver-win64/
  - `chromedriver.exe`: ChromeDriver binary used by Selenium. See ChromeDriver section below.

- convert scripts/
  - `csv_to_excel.py`: Converts CSV files to `.xlsx`.
  - `standardized_crop.py`: Normalizes crop name variants and maps them to codes using lookup files.

- data store/
  - `agriculture_data_coded.csv`: Coded dataset (crop codes instead of names) used for modeling or analysis.
  - `agriculture_data_complete.csv`: Full dataset with raw/cleaned fields.
  - `converted_data.xlsx`: Example converted output.
  - `crop_coding_system.csv`: Lookup table mapping crop names to codes.

ChromeDriver (Selenium) information
- Location: The repository contains a ChromeDriver binary at `chromedriver-win64/chromedriver.exe`.
- Usage options:
  - Option A (recommended): Add the `chromedriver-win64` folder to your system `PATH` so Selenium can find the driver automatically.
  - Option B: Specify the executable path in your Selenium code (example below):

```python
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

service = Service(chromedriver.exe)
options = Options()
# options.add_argument('--headless')  # uncomment if headless desired
driver = webdriver.Chrome(service=service, options=options)
```

- Compatibility: Ensure the ChromeDriver version matches your installed Chrome browser major version. If Chrome updates, download the matching ChromeDriver from the official site and replace the binary.
- Security: The binary is included for convenience; avoid committing updated or unnecessary binaries to shared repos unless intended.

Safety notes
- Secrets: Do not commit API tokens or credentials (e.g., Telegram bot tokens). Use environment variables or a local `.env` excluded from version control.
- Backups: `data store/` contains primary CSVs — back these up before running destructive scripts.

Contributing
- Use branches for changes and open PRs.
- When updating lookup files (`crop_coding_system.csv`, `crop_master_list.json`) add an entry to `checkpoint.json` describing the change.

Troubleshooting
- If `pip install -r requirements.txt` fails, inspect `requirements.txt` for problematic pins or platform-specific wheels.
- CSV encoding issues: specify `encoding` when opening CSVs (e.g., `utf-8`, `latin1`).

Contact
- For questions about scripts or dataset meaning, contact the repository maintainer or data owner.

License
- No license file included. Add a `LICENSE` if you want to clarify reuse terms.

-- End of README --
Agri_Census — Project README

Project overview
- Purpose: Central repository for agricultural data processing and conversion scripts used to standardize, analyze, and export crop-related datasets.
- Location: This workspace root contains data files, conversion scripts, and small utilities.

Quick start
- Install dependencies:

```bash
pip install -r requirements.txt
```

- Common commands:
- Run tests or quick checks: `python script.py`
- Run the Telegram helper (if configured): `python telegram.py`

Files at repository root
- checkpoint.json: Project checkpoint / metadata file used by scripts or manual tracking.
- chtest.py: Small test/harness script used for quick checks.
- crop_master_list.json: Master list of crop names/metadata used by scripts.
- req.txt and requ.txt:Requirements  files listing Python packages; use `requirements.txt` for installation (this repo used `pip install -r requirements.txt`).
- tele_test.csv: Example CSV used by Telegram/testing flows.
- telegram.py: Telegram integration helper (bot or message sender). Review for tokens before running.

Folders
- convert scripts/
  - csv_to_excel.py: Script to convert CSV files to Excel format with optional formatting and output path control.
  - standardized_crop.py: Script to standardize crop names and map them to codes or canonical forms.

- data store/
  - agriculture_data_coded.csv: Coded dataset (crop codes instead of names) used for modeling or analysis.
  - agriculture_data_complete.csv: Full dataset with raw/cleaned fields.
  - crop_coding_system.csv: Lookup table mapping crop names to codes (used by `standardized_crop.py`).

What each file does (detailed)
- `checkpoint.json`: Stores progress metadata or checkpoints for long-running processing runs; inspect before modifying.
- `chtest.py`: Quick integration/behavior checks. Use it to validate environment.
- `crop_master_list.json`: JSON file containing canonical crop names, categories, or additional attributes used by standardization scripts.
- `req.txt` and `requ.txt`: Dependency lists. Prefer `requ.txt` if it contains the latest requirements.
- `tele_test.csv`: Small sample CSV for testing Telegram message formatting or payloads.
- `telegram.py`: Contains functions to send messages or interact with Telegram. Verify environment variables for credentials before use.

Folder contents
- `convert scripts/`
  - `csv_to_excel.py`: Converts CSVs to `.xlsx`. Useful when sharing data with stakeholders who prefer spreadsheets.
  - `standardized_crop.py`: Normalizes crop name variants and maps them to codes using `crop_coding_system.csv` or `crop_master_list.json`.

- `data store/`
  - `agriculture_data_coded.csv`: Output of standardization that replaces textual crop names with numeric/string codes.
  - `agriculture_data_complete.csv`: Primary dataset (raw or cleaned). Use this as the primary input for analytic scripts.
  - `crop_coding_system.csv`: Lookup table used by standardization and mapping scripts.

Usage notes and safety
- Secrets: Do not commit API tokens or credentials (e.g., Telegram bot tokens). Put them in environment variables or a local `.env` excluded from version control.
- Backups: `data store/` contains primary CSVs — back these up before running destructive scripts.

Contributing
- Add small, focused changes as branches and open PRs.
- Update `crop_master_list.json` and `crop_coding_system.csv` carefully; include a short changelog entry in `checkpoint.json` when you change lookups.

Troubleshooting
- If `pip install -r requ.txt` fails, check `requ.txt` and `req.txt` differences.
- If encoding issues occur with CSVs, ensure the correct `encoding` parameter is passed to file-open calls (e.g., `utf-8` or `latin1`).

Contact
- For questions about scripts or dataset meaning, reach out to the repository maintainer or the data owner.

License
- No license file included. Add `LICENSE` if you want to clarify reuse terms.


-- End of README --
