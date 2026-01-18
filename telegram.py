# -------------------------------------------------------------
#  FULLY OPTIMIZED AGRICULTURE SCRAPER - CORRECTED VERSION
#  Features:
#   ✔ Correctly extracts TOTAL AREA from "ALL CLASSES" row (last column)
#   ✔ Multiple table extraction methods
#   ✔ Better error handling and debugging
#   ✔ Dynamic CSV + Master Crop List + Checkpoints
#   ✔ Stable selenium navigation
#   ✔ Clean logging
#   ✔ Telegram alerts for errors and progress
# -------------------------------------------------------------
import requests
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import UnexpectedAlertPresentException, TimeoutException

import time
import pandas as pd
import re
import os
import json

# ----------------------------------------------------------------
# DRIVER SETUP
# ----------------------------------------------------------------
driver_path = r"chromedriver-win64\chromedriver.exe"
service = Service(driver_path)

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--window-size=1920,1080')
chrome_options.page_load_strategy = 'eager'

driver = webdriver.Chrome(service=service, options=chrome_options)
wait = WebDriverWait(driver, 12)

# ----------------------------------------------------------------
# FILE NAMES
# ----------------------------------------------------------------
CSV_FILENAME = 'telegram.csv'
CHECKPOINT_FILE = 'checkpoint.json'
CROP_MASTER_FILE = 'crop_master_list.json'
# ----------------------------------------------------------------
# TELEGRAM CONFIGURATION
# ----------------------------------------------------------------
TELEGRAM_BOT_TOKEN =   # From @BotFather
TELEGRAM_CHAT_ID =       # Your chat ID
TELEGRAM_API_URL = 
# Base fixed columns
BASE_COLUMNS = ['State', 'District', 'Tehsil', 'Year', 'Total_Area_Hectares']

# ----------------------------------------------------------------
# MASTER CROP LIST LOAD/SAVE
# ----------------------------------------------------------------

def load_crop_master_list():
    """Load crop list from file or create new."""
    if os.path.exists(CROP_MASTER_FILE):
        with open(CROP_MASTER_FILE, 'r') as f:
            return json.load(f)

    return BASE_COLUMNS + [
        'PADDY', 'WHEAT', 'MAIZE', 'SUGARCANE', 'COTTON',
        'GROUNDNUT', 'COCONUT', 'SOYABEAN', 'TOTAL OIL SEEDS'
    ]


def save_crop_master_list(master_list):
    with open(CROP_MASTER_FILE, 'w') as f:
        json.dump(master_list, f)


def update_crop_master_list(new_crops):
    """Add new crops dynamically."""
    master_list = load_crop_master_list()
    added = []

    for c in new_crops:
        if c not in master_list:
            master_list.append(c)
            added.append(c)

    if added:
        save_crop_master_list(master_list)
        print(f"🌱 Added new crops → {added}")

    return master_list

# ----------------------------------------------------------------
# CHECKPOINT SYSTEM
# ----------------------------------------------------------------

def load_checkpoint():
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, 'r') as f:
            return json.load(f)
    return {'completed_tehsils': [], 'current_state': None, 'current_district': None}


def save_checkpoint(completed_tehsils, current_state=None, current_district=None):
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump({
            'completed_tehsils': completed_tehsils,
            'current_state': current_state,
            'current_district': current_district
        }, f)

# ----------------------------------------------------------------
# CSV INITIALIZATION
# ----------------------------------------------------------------

def initialize_csv():
    master = load_crop_master_list()

    if not os.path.exists(CSV_FILENAME):
        df = pd.DataFrame(columns=master)
        df.to_csv(CSV_FILENAME, index=False)
        print(f"📁 New CSV created with {len(master)} columns")
        return

    df = pd.read_csv(CSV_FILENAME)

    # Add missing columns
    for col in master:
        if col not in df.columns:
            df[col] = 0

    # Reorder
    df = df[master]
    df.to_csv(CSV_FILENAME, index=False)
    print(f"📋 CSV updated → {len(master)} total columns")

# ----------------------------------------------------------------
# ALERT HANDLING
# ----------------------------------------------------------------

def handle_alert():
    try:
        alert = driver.switch_to.alert
        alert.accept()
        time.sleep(0.4)
        return True
    except:
        return False

# ----------------------------------------------------------------
# SAFE DROPDOWN OPTION GETTER
# ----------------------------------------------------------------

def get_dropdown_options_safe(dropdown_id):
    try:
        dropdown = wait.until(EC.presence_of_element_located((By.ID, dropdown_id)))
        select = Select(dropdown)
        items = []

        for opt in select.options:
            text = opt.text.strip()
            if text and text not in ["", "--Select--"]:
                val = opt.get_attribute('value') or ""
                items.append((val, text))

        return items

    except:
        handle_alert()
        return []

# ----------------------------------------------------------------
# CORRECTED TOTAL AREA EXTRACTION - FIXED VERSION
# ----------------------------------------------------------------

def extract_total_area():
    """
    CORRECTED: Extracts TOTAL AREA from the "ALL CLASSES" row's LAST COLUMN
    Specifically looks for the pattern in the agricultural census tables
    """
    try:
        # Wait for table to load
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        time.sleep(2.0)

        tables = driver.find_elements(By.TAG_NAME, "table")
        print(f"      🔍 Scanning {len(tables)} tables for data...")

        for table_idx, tbl in enumerate(tables):
            rows = tbl.find_elements(By.TAG_NAME, "tr")
            
            # Look for tables that have the agricultural census structure
            if len(rows) < 10:  # Skip small tables
                continue
                
            print(f"      📊 Checking table {table_idx+1} ({len(rows)} rows)")

            for row_idx, row in enumerate(rows):
                cells = row.find_elements(By.TAG_NAME, "td")
                row_text = row.text.strip()
                
                # Skip rows with insufficient cells
                if len(cells) < 6:
                    continue

                # METHOD 1: Look for "ALL CLASSES" row - THIS IS THE MAIN TARGET
                if "ALL CLASSES" in row_text.upper():
                    print(f"      ✅ FOUND 'ALL CLASSES' ROW: {row_text}")
                    
                    # The last cell should contain the TOTAL AREA
                    last_cell = cells[-1]
                    area_text = last_cell.text.strip()
                    
                    # If empty, try to get text from nested elements
                    if not area_text:
                        try:
                            area_text = last_cell.find_element(By.TAG_NAME, "div").text.strip()
                        except:
                            # Try any nested element
                            nested = last_cell.find_elements(By.XPATH, ".//*")
                            for elem in nested:
                                if elem.text.strip():
                                    area_text = elem.text.strip()
                                    break
                    
                    print(f"      📐 Raw area text from last cell: '{area_text}'")
                    
                    # Handle NEG cases
                    if area_text.upper() in ["NEG", "NEGLIGIBLE", "NEG.", "-", "--", "NA", "N/A"]:
                        print("      ⚠ Area is negligible")
                        return 0.0
                    
                    # Clean and parse the numeric value
                    area_text_clean = area_text.replace(",", "").strip()
                    
                    try:
                        area_value = float(area_text_clean)
                        print(f"      ✅ SUCCESS: Extracted area = {area_value} ha")
                        return area_value
                    except ValueError:
                        print(f"      ❌ Could not parse area value: '{area_text}'")
                        continue

        # METHOD 2: If no "ALL CLASSES" row found, look for "LARGE" row as fallback
        print("      🔄 No 'ALL CLASSES' row found, checking for 'LARGE' row...")
        for table_idx, tbl in enumerate(tables):
            rows = tbl.find_elements(By.TAG_NAME, "tr")
            
            for row_idx, row in enumerate(rows):
                cells = row.find_elements(By.TAG_NAME, "td")
                row_text = row.text.strip()
                
                if len(cells) >= 6 and "LARGE" in row_text.upper():
                    print(f"      ✅ FOUND 'LARGE' ROW: {row_text}")
                    
                    # Extract from last cell
                    last_cell = cells[-1]
                    area_text = last_cell.text.strip()
                    
                    if not area_text:
                        try:
                            area_text = last_cell.find_element(By.TAG_NAME, "div").text.strip()
                        except:
                            pass
                    
                    print(f"      📐 Raw area text from LARGE row: '{area_text}'")
                    
                    if area_text and area_text.upper() not in ["NEG", "NEGLIGIBLE", "NEG."]:
                        try:
                            area_value = float(area_text.replace(",", ""))
                            print(f"      ✅ SUCCESS: Extracted area from LARGE row = {area_value} ha")
                            return area_value
                        except:
                            pass

        # METHOD 3: Final fallback - look for any substantial numeric value in larger tables
        print("      🔄 Final fallback: searching for any substantial data...")
        for table_idx, tbl in enumerate(tables):
            rows = tbl.find_elements(By.TAG_NAME, "tr")
            
            if len(rows) > 15:  # Likely the main data table
                for row_idx, row in enumerate(rows):
                    cells = row.find_elements(By.TAG_NAME, "td")
                    if len(cells) >= 6:
                        # Check last 3 columns for substantial values
                        for i in range(-1, -4, -1):
                            cell_text = cells[i].text.strip().replace(",", "")
                            if cell_text and cell_text.replace('.', '').isdigit():
                                try:
                                    area = float(cell_text)
                                    if area > 10:  # Only accept substantial values
                                        print(f"      ✅ FOUND substantial value in column {i}: {area} ha")
                                        return area
                                except:
                                    pass

        print("      ❌ No suitable data found in any table")
        return 0.0

    except Exception as e:
        print(f"      ❌ extract_total_area error: {e}")
        return 0.0

# -------------------------------------------------------------
# PAGE SETUP: (year, table, social group)
# -------------------------------------------------------------

def setup_fixed_values():
    """Select 2015-16 → CROPPING PATTERN → ALL SOCIAL GROUPS"""
    try:
        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_ddlYear'))
        )).select_by_visible_text('2015-16')
        time.sleep(0.3)

        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_ddlTables'))
        )).select_by_visible_text('CROPPING PATTERN')
        time.sleep(0.3)

        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_ddlSocialGroup'))
        )).select_by_visible_text('ALL SOCIAL GROUPS')
        time.sleep(0.3)

        return True
    except Exception as e:
        print(f"❌ setup_fixed_values failed: {e}")
        return False

# -------------------------------------------------------------
# STABLE SAFE CLICK
# -------------------------------------------------------------

def safe_click(element):
    try:
        driver.execute_script("arguments[0].click();", element)
        return True
    except:
        return False

# -------------------------------------------------------------
# NAVIGATION: SUBMIT → EXTRACT → BACK
# -------------------------------------------------------------

def submit_and_extract():
    """Click Submit, extract table, then go back."""
    try:
        submit_btn = wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_btnSubmit')
        ))

        safe_click(submit_btn)
        
        # Improved waiting for table
        try:
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
            print("      ✅ Table loaded successfully")
        except TimeoutException:
            print("      ⚠ Table not found after submit, checking page content...")
            page_text = driver.page_source
            if "table" not in page_text.lower():
                print("      ❌ No table found on page")
                driver.back()
                return 0.0

        # Additional wait for data to populate
        time.sleep(2.0)

        # Extract total area - THIS IS THE KEY FUNCTION
        area = extract_total_area()

        # Go back using built-in BACK button on site
        try:
            back_btn = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//input[contains(@value, 'Back') or contains(@value, 'BACK')]")
            ))
            safe_click(back_btn)
            print("      ↩ Navigated back using site button")
        except:
            driver.back()
            print("      ↩ Navigated back using browser back")
            time.sleep(1.5)

        return area

    except Exception as e:
        print(f"❌ submit_and_extract error: {e}")
        try:
            driver.back()
            time.sleep(1.5)
        except:
            pass
        return 0.0

# -------------------------------------------------------------
# GET ALL CROPS
# -------------------------------------------------------------

def get_all_crops():
    """Returns list of (value, name) for crop dropdown."""
    return get_dropdown_options_safe("ContentPlaceHolder1_ddlCrop")

# -------------------------------------------------------------
# ADD ROW TO CSV (with dynamic columns)
# -------------------------------------------------------------

def append_to_csv(data_dict):
    """
    Writes tehsil data into the CSV with dynamic column handling.
    Keeps BASE_COLUMNS on the left.
    Adds any new crops to master list.
    """
    try:
        current_master = load_crop_master_list()
        new_crops = []

        # Detect new crops
        for k in data_dict.keys():
            if k not in current_master and k not in BASE_COLUMNS:
                new_crops.append(k)

        # Update master crop list if needed
        if new_crops:
            current_master = update_crop_master_list(new_crops)
            initialize_csv()  # ensure CSV has new columns

        # Read existing CSV
        if os.path.exists(CSV_FILENAME) and os.path.getsize(CSV_FILENAME) > 0:
            df = pd.read_csv(CSV_FILENAME)
        else:
            df = pd.DataFrame(columns=current_master)

        # Add any missing columns
        for col in current_master:
            if col not in df.columns:
                df[col] = 0

        # Create ordered row
        row = {}
        for col in current_master:
            if col in data_dict:
                row[col] = data_dict[col]
            elif col in BASE_COLUMNS:
                row[col] = data_dict.get(col, "")
            else:
                row[col] = 0  # crop not present → zero

        # Append row & save CSV
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
        df = df[current_master]  # reorder
        df.to_csv(CSV_FILENAME, index=False)

        print(f"💾 Saved → {data_dict['Tehsil']} ({len(current_master)} columns)")
        return True

    except Exception as e:
        print(f"❌ append_to_csv failed: {e}")
        return False

# =============================================================
# TELEGRAM ALERT FUNCTIONS
# =============================================================

def send_telegram_alert(message, error_type="ERROR"):
    """Send alert to Telegram"""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create formatted message
        if error_type == "ERROR":
            emoji = "🚨"
            prefix = "SCRIPT ERROR"
        elif error_type == "COMPLETED":
            emoji = "✅"
            prefix = "SCRIPT COMPLETED"
        elif error_type == "PROGRESS":
            emoji = "📊"
            prefix = "SCRIPT PROGRESS"
        else:
            emoji = "ℹ️"
            prefix = "SCRIPT INFO"
        
        formatted_msg = f"{emoji} {prefix}\n"
        formatted_msg += f"⏰ {timestamp}\n"
        formatted_msg += f"📝 {message}"
        
        # Send to Telegram
        payload = {
            'chat_id': TELEGRAM_CHAT_ID,
            'text': formatted_msg,
            'parse_mode': 'HTML'
        }
        
        response = requests.post(TELEGRAM_API_URL, data=payload, timeout=10)
        
        if response.status_code == 200:
            print(f"📱 Telegram alert sent successfully")
            return True
        else:
            print(f"⚠ Failed to send Telegram alert: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Telegram alert error: {e}")
        return False

# -------------------------------------------------------------
# MAIN TEHSIL SCRAPER (optimized)
# -------------------------------------------------------------

def scrape_tehsil_data_fast(state_val, state_name, district_val, district_name, tehsil_val, tehsil_name):
    """
    Optimized scraper:
      ✔ No full-page reload
      ✔ Uses back button
      ✔ Extracts fast
      ✔ Handles 6-column table
      ✔ Stores all crops dynamically
    """

    print(f"\n🔍 Scraping: {state_name} → {district_name} → {tehsil_name}")

    try:
        # Select state
        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, "ContentPlaceHolder1_ddlState"))
        )).select_by_value(state_val)
        time.sleep(1.0)

        # Select district
        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, "ContentPlaceHolder1_ddlDistrict"))
        )).select_by_value(district_val)
        time.sleep(1.0)

        # Select tehsil
        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, "ContentPlaceHolder1_ddlTehsil"))
        )).select_by_value(tehsil_val)
        time.sleep(1.0)

        # Get all crops
        crop_list = get_all_crops()
        print(f"   🌾 Found {len(crop_list)} crops")

        record = {
            "State": state_name,
            "District": district_name,
            "Tehsil": tehsil_name,
            "Year": "2015-16",
            "Total_Area_Hectares": 0.0
        }

        total_area_accumulated = 0.0

        # Cached dropdown after filters
        crop_dropdown = wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_ddlCrop'))
        )

        for idx, (crop_val, crop_name) in enumerate(crop_list, start=1):
            clean_name = crop_name.upper().strip()

            print(f"   🌱 [{idx}/{len(crop_list)}] {clean_name}")

            try:
                # Select crop
                Select(crop_dropdown).select_by_value(crop_val)
                time.sleep(0.5)

                # Submit → Extract → Back
                area = submit_and_extract()
                print(f"      ✔ Area = {area} ha")

                # Store in record
                record[clean_name] = area
                total_area_accumulated += area

                # Re-select dropdowns after back-navigation
                Select(wait.until(EC.element_to_be_clickable(
                    (By.ID, "ContentPlaceHolder1_ddlState"))
                )).select_by_value(state_val)
                time.sleep(0.8)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.ID, "ContentPlaceHolder1_ddlDistrict"))
                )).select_by_value(district_val)
                time.sleep(0.8)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.ID, "ContentPlaceHolder1_ddlTehsil"))
                )).select_by_value(tehsil_val)
                time.sleep(0.8)

                # Re-cache dropdown
                crop_dropdown = wait.until(EC.element_to_be_clickable(
                    (By.ID, 'ContentPlaceHolder1_ddlCrop'))
                )

            except Exception as e:
                print(f"      ❌ Crop failed: {e}")
                continue

        record["Total_Area_Hectares"] = total_area_accumulated
        print(f"   ✅ Completed {tehsil_name} → {total_area_accumulated} ha")

        return record

    except Exception as e:
        print(f"❌ scrape_tehsil_data_fast failed: {e}")
        return None

# -------------------------------------------------------------
# MAIN ORCHESTRATION
# -------------------------------------------------------------

def main():
    print("\n🚀 STARTING AGRICULTURE SCRAPER - CORRECTED VERSION")
    print("------------------------------------------------")
    print("✔ Correct TOTAL AREA extraction from ALL CLASSES row")
    print("✔ Dynamic CSV expansion")
    print("✔ Stable tehsil-level data extraction")
    print("✔ Accurate area detection from last column")
    print("------------------------------------------------\n")

    # Initialize CSV and checkpoint
    initialize_csv()
    checkpoint = load_checkpoint()
    completed_tehsils = checkpoint.get("completed_tehsils", [])
    resume_state = checkpoint.get("current_state")
    resume_district = checkpoint.get("current_district")

    # Send start alert
    send_telegram_alert("🚀 Agriculture Scraper started successfully!", "INFO")

    # Open page
    driver.get("https://agcensus.da.gov.in/TalukCharacteristics.aspx")
    time.sleep(2)

    # Set fixed options (Year, Table, Social Group)
    if not setup_fixed_values():
        print("❌ Could not set up initial dropdown values.")
        send_telegram_alert("Failed to setup initial values", "ERROR")
        return

    # Get all states
    states = get_dropdown_options_safe('ContentPlaceHolder1_ddlState')
    print(f"🌍 Total States: {len(states)}")

    # Flags
    resume_mode = resume_state is not None

    # --------------------------------------------------------
    # STATE LOOP
    # --------------------------------------------------------
    for s_i, (state_val, state_name) in enumerate(states, start=1):

        # Resume logic
        if resume_mode and state_name != resume_state:
            continue
        elif resume_mode and state_name == resume_state:
            resume_mode = False

        print(f"\n🏛️ STATE {s_i}/{len(states)} → {state_name}")

        # Select state
        Select(wait.until(EC.element_to_be_clickable(
            (By.ID, 'ContentPlaceHolder1_ddlState'))
        )).select_by_value(state_val)
        time.sleep(1.2)

        # Get districts
        districts = get_dropdown_options_safe('ContentPlaceHolder1_ddlDistrict')
        print(f"   🗺️ Districts: {len(districts)}")

        # Reset district resume flag
        dist_resume_mode = resume_district is not None

        # --------------------------------------------------------
        # DISTRICT LOOP
        # --------------------------------------------------------
        for d_i, (district_val, district_name) in enumerate(districts, start=1):

            # Resume logic for district
            if dist_resume_mode and district_name != resume_district:
                continue
            elif dist_resume_mode and district_name == resume_district:
                dist_resume_mode = False

            print(f"   🏙️ DISTRICT {d_i}/{len(districts)} → {district_name}")

            # Select district
            Select(wait.until(EC.element_to_be_clickable(
                (By.ID, 'ContentPlaceHolder1_ddlDistrict'))
            )).select_by_value(district_val)
            time.sleep(1.2)

            # Get tehsils
            tehsils = get_dropdown_options_safe('ContentPlaceHolder1_ddlTehsil')
            print(f"      📍 Tehsils: {len(tehsils)}")

            # --------------------------------------------------------
            # TEHSIL LOOP
            # --------------------------------------------------------
            for t_i, (tehsil_val, tehsil_name) in enumerate(tehsils, start=1):

                tehsil_id = f"{state_name}_{district_name}_{tehsil_name}"

                # Skip completed tehsils
                if tehsil_id in completed_tehsils:
                    print(f"      ⏩ Skipping (already done) → {tehsil_name}")
                    continue

                print(f"      🌾 TEHSIL {t_i}/{len(tehsils)} → {tehsil_name}")

                # SCRAPE TEHSIL
                tehsil_data = scrape_tehsil_data_fast(
                    state_val, state_name,
                    district_val, district_name,
                    tehsil_val, tehsil_name
                )

                # If success, append to CSV
                if tehsil_data:
                    if append_to_csv(tehsil_data):
                        completed_tehsils.append(tehsil_id)
                        save_checkpoint(
                            completed_tehsils,
                            current_state=state_name,
                            current_district=district_name
                        )
                        
                        # Send progress update every 5 tehsils
                        if len(completed_tehsils) % 5 == 0:
                            send_telegram_alert(
                                f"✅ Scraped {len(completed_tehsils)} tehsils\n"
                                f"📍 Currently at: {state_name} → {district_name} → {tehsil_name}",
                                "PROGRESS"
                            )
                else:
                    print(f"      ❌ Failed at tehsil: {tehsil_name}")

                print(f"      📊 Progress → {len(completed_tehsils)} tehsils saved")

    print("\n🎉 SCRAPING COMPLETED!")
    print(f"📦 Total Tehsils Scraped: {len(completed_tehsils)}")
    send_telegram_alert("🎉 Scraping completed successfully!", "COMPLETED")

# -------------------------------------------------------------
# TEST FUNCTION FOR DEBUGGING
# -------------------------------------------------------------

def test_single_crop():
    """Test function to debug table extraction with one crop"""
    print("\n🧪 TESTING SINGLE CROP EXTRACTION")
    
    driver.get("https://agcensus.da.gov.in/TalukCharacteristics.aspx")
    time.sleep(2)
    
    if not setup_fixed_values():
        print("❌ Setup failed")
        return
    
    # Get states and select first one
    states = get_dropdown_options_safe('ContentPlaceHolder1_ddlState')
    if not states:
        print("❌ No states found")
        return
        
    state_val, state_name = states[0]
    print(f"Testing with state: {state_name}")
    
    Select(wait.until(EC.element_to_be_clickable(
        (By.ID, 'ContentPlaceHolder1_ddlState'))
    )).select_by_value(state_val)
    time.sleep(1.2)
    
    # Get districts and select first one
    districts = get_dropdown_options_safe('ContentPlaceHolder1_ddlDistrict')
    if not districts:
        print("❌ No districts found")
        return
        
    district_val, district_name = districts[0]
    print(f"Testing with district: {district_name}")
    
    Select(wait.until(EC.element_to_be_clickable(
        (By.ID, 'ContentPlaceHolder1_ddlDistrict'))
    )).select_by_value(district_val)
    time.sleep(1.2)
    
    # Get tehsils and select first one
    tehsils = get_dropdown_options_safe('ContentPlaceHolder1_ddlTehsil')
    if not tehsils:
        print("❌ No tehsils found")
        return
        
    tehsil_val, tehsil_name = tehsils[0]
    print(f"Testing with tehsil: {tehsil_name}")
    
    Select(wait.until(EC.element_to_be_clickable(
        (By.ID, 'ContentPlaceHolder1_ddlTehsil'))
    )).select_by_value(tehsil_val)
    time.sleep(1.2)
    
    # Select first crop
    crop_list = get_all_crops()
    if not crop_list:
        print("❌ No crops found")
        return
        
    crop_val, crop_name = crop_list[0]
    print(f"Testing with crop: {crop_name}")
    
    Select(wait.until(EC.element_to_be_clickable(
        (By.ID, 'ContentPlaceHolder1_ddlCrop'))
    )).select_by_value(crop_val)
    time.sleep(0.5)
    
    # Submit and debug
    submit_btn = wait.until(EC.element_to_be_clickable(
        (By.ID, 'ContentPlaceHolder1_btnSubmit')
    ))
    submit_btn.click()
    time.sleep(3)
    
    # Test extraction
    area = extract_total_area()
    print(f"🧪 TEST RESULT: Area = {area}")
    
    # Go back
    driver.back()
    time.sleep(2)

# -------------------------------------------------------------
# MAIN EXECUTION WITH TELEGRAM ALERTS
# -------------------------------------------------------------

if __name__ == "__main__":
    try:
        # Uncomment the next line to test with just one crop first
        # test_single_crop()
        
        # Run main scraping function
        main()
        
    except Exception as e:
        error_msg = str(e)
        print(f"\n❌ UNEXPECTED ERROR: {error_msg}")
        import traceback
        traceback.print_exc()
        
        # Send error alert to Telegram
        error_details = f"Script crashed with error:\n{error_msg[:500]}"  # Limit to 500 chars
        send_telegram_alert(error_details, "ERROR")
        
    finally:
        print("\n🛑 Closing browser...")
        try:
            driver.quit()
        except:
            pass
        print("✅ Browser closed safely. Script finished.\n")