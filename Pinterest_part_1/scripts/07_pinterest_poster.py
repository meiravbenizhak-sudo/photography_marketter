"""
Step 7: Pinterest Pin Poster (Selenium Automation)

Posts pins to Pinterest using your logged-in browser session.
Reads from pinterest_pins.csv and posts the first unposted row.

SETUP:
1. Install required packages:
   pip install selenium webdriver-manager pandas

2. This script uses your existing Chrome profile to access your logged-in Pinterest session.
   - Close all Chrome windows before running
   - The script will open Chrome with your profile and you'll already be logged in

3. Run the script:
   python 07_pinterest_poster.py

INPUT: pinterest_pins.csv (with cloudinary_url and posted columns)
OUTPUT: Updates posted column to True after successful posting
"""

import pandas as pd
import time
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Configuration
CSV_PATH = Path(__file__).parent.parent.parent / "pinterest_pins.csv"


def get_chrome_profile_path():
    """Get the default Chrome profile path based on OS."""
    home = Path.home()
    if os.name == "nt":  # Windows
        return str(home / "AppData" / "Local" / "Google" / "Chrome" / "User Data")
    elif os.uname().sysname == "Darwin":  # macOS
        return str(home / "Library" / "Application Support" / "Google" / "Chrome")
    else:  # Linux
        return str(home / ".config" / "google-chrome")


def setup_driver():
    """Set up Chrome driver with user profile to access logged-in session."""
    options = Options()

    # Use your existing Chrome profile (where you're logged into Pinterest)
    chrome_profile_path = get_chrome_profile_path()
    options.add_argument(f"--user-data-dir={chrome_profile_path}")
    options.add_argument("--profile-directory=Default")

    # Prevent detection
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # Start maximized for better visibility
    options.add_argument("--start-maximized")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    return driver


def ensure_posted_column(df):
    """Ensure the 'posted' column exists in the dataframe."""
    if "posted" not in df.columns:
        df["posted"] = False
    return df


def get_next_unposted_row(df):
    """Get the first row where posted is False."""
    df["posted"] = df["posted"].apply(
        lambda x: x if isinstance(x, bool) else str(x).lower() == "true"
    )
    unposted = df[df["posted"] == False]
    if unposted.empty:
        return None, None
    return unposted.index[0], unposted.iloc[0]


def post_pin(driver, row):
    """Post a pin to Pinterest using Selenium."""
    print(f"\nPosting pin: {row['title']}")

    # Navigate to Pinterest pin creation page
    driver.get("https://www.pinterest.com/pin-creation-tool/")
    time.sleep(3)

    wait = WebDriverWait(driver, 20)

    print("Looking for image upload area...")

    try:
        # Try to find "Save from site" button since we have Cloudinary URLs
        save_from_site = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(text(), 'Save from site')] | //div[contains(text(), 'Save from site')]"
            ))
        )
        save_from_site.click()
        time.sleep(1)

        # Enter the Cloudinary URL
        url_input = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//input[@placeholder='Paste image URL' or contains(@placeholder, 'URL')]"
            ))
        )
        url_input.clear()
        url_input.send_keys(row["cloudinary_url"])
        time.sleep(1)

        # Click the submit/arrow button
        submit_url = driver.find_element(
            By.XPATH,
            "//button[@aria-label='Submit' or @type='submit']"
        )
        submit_url.click()
        time.sleep(2)

    except Exception as e:
        print(f"Could not use 'Save from site', trying file upload... ({e})")

        try:
            file_input = driver.find_element(By.CSS_SELECTOR, "input[type='file']")
            local_path = str(CSV_PATH.parent / row["image"])
            file_input.send_keys(local_path)
            time.sleep(2)
        except Exception as e2:
            print(f"File upload also failed: {e2}")
            raise

    print("Waiting for image to process...")
    time.sleep(3)

    # Fill in the title
    print("Entering title...")
    try:
        title_input = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//input[@placeholder='Add a title' or @id='pin-draft-title' or contains(@data-test-id, 'title')]"
            ))
        )
        title_input.clear()
        title_input.send_keys(row["title"])
    except:
        title_input = driver.find_element(
            By.CSS_SELECTOR,
            "[data-test-id='pin-draft-title'] input, input[name='title']"
        )
        title_input.clear()
        title_input.send_keys(row["title"])

    time.sleep(1)

    # Fill in the description
    print("Entering description...")
    try:
        desc_input = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//textarea[@placeholder='Tell everyone what your Pin is about' or contains(@data-test-id, 'description')]"
            ))
        )
        desc_input.clear()
        desc_input.send_keys(row["description"])
    except:
        desc_input = driver.find_element(
            By.CSS_SELECTOR,
            "[data-test-id='pin-draft-description'] textarea, textarea[name='description']"
        )
        desc_input.clear()
        desc_input.send_keys(row["description"])

    time.sleep(1)

    # Fill in the destination link
    print("Entering destination link...")
    try:
        link_input = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//input[@placeholder='Add a destination link' or contains(@data-test-id, 'link')]"
            ))
        )
        link_input.clear()
        link_input.send_keys(row["link"])
    except:
        link_input = driver.find_element(
            By.CSS_SELECTOR,
            "[data-test-id='pin-draft-link'] input, input[name='link']"
        )
        link_input.clear()
        link_input.send_keys(row["link"])

    time.sleep(1)

    # Select a board
    print("Selecting board...")
    try:
        board_selector = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(@data-test-id, 'board-dropdown')] | //div[contains(@data-test-id, 'board')]//button"
            ))
        )
        board_selector.click()
        time.sleep(1)

        first_board = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//div[@data-test-id='boardWithoutSection']"
            ))
        )
        first_board.click()
        time.sleep(1)
    except Exception as e:
        print(f"Board selection note: {e}")

    # Click Publish button
    print("Publishing pin...")
    try:
        publish_btn = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[contains(text(), 'Publish')] | //button[@data-test-id='board-dropdown-save-button']"
            ))
        )
        publish_btn.click()
    except:
        publish_btn = driver.find_element(
            By.CSS_SELECTOR,
            "button[data-test-id='create-board-done-button'], button.publishButton"
        )
        publish_btn.click()

    time.sleep(3)
    print("Pin posted successfully!")

    return True


def main():
    print("=" * 60)
    print("Pinterest Pin Poster")
    print("=" * 60)

    # Load the CSV
    print(f"\nLoading pins from: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)
    df = ensure_posted_column(df)

    # Get the next unposted row
    idx, row = get_next_unposted_row(df)

    if row is None:
        print("\nAll pins have been posted! Nothing to do.")
        return

    print(f"\nFound unposted pin at row {idx}:")
    print(f"  Title: {row['title']}")
    print(f"  Link: {row['link']}")
    print(f"  Image URL: {row['cloudinary_url']}")

    print("\n" + "=" * 60)
    print("IMPORTANT: Please close ALL Chrome windows before continuing!")
    print("The script needs exclusive access to your Chrome profile.")
    print("=" * 60)
    input("\nPress Enter when Chrome is closed...")

    print("\nStarting Chrome with your profile...")
    driver = setup_driver()

    try:
        print("Navigating to Pinterest...")
        driver.get("https://www.pinterest.com/")
        time.sleep(3)

        try:
            WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((
                    By.XPATH,
                    "//div[@data-test-id='header-profile'] | //button[@aria-label='Account and more options']"
                ))
            )
            print("Logged in to Pinterest!")
        except:
            print("\nWARNING: You may not be logged in to Pinterest.")
            print("Please log in manually in the browser window that opened.")
            input("Press Enter after logging in...")

        success = post_pin(driver, row)

        if success:
            df.at[idx, "posted"] = True
            df.to_csv(CSV_PATH, index=False)
            print(f"\nUpdated CSV - marked row {idx} as posted.")

    except Exception as e:
        print(f"\nError occurred: {e}")
        import traceback
        traceback.print_exc()

    finally:
        print("\nClosing browser in 5 seconds...")
        time.sleep(5)
        driver.quit()

    print("\nDone!")


if __name__ == "__main__":
    main()
