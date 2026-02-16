"""
Step 6: Generate Pinterest Bulk Upload CSV

Creates a CSV file formatted for Pinterest's bulk upload feature with:
- Title, Media URL, Pinterest board, Thumbnail, Description, Link, Publish date, Keywords

Uses Gemini API to generate SEO-optimized keywords for each pin.

SETUP:
Add Gemini API key to .env:
    GEMINI_API_KEY=your_api_key

INPUT: pinterest_pins.csv
OUTPUT: pinterest_bulk_16_2.csv (or custom filename)
"""

import pandas as pd
import os
import time
import warnings
from pathlib import Path
from datetime import datetime, timedelta

warnings.filterwarnings('ignore')

# Configuration
ENV_PATH = Path(__file__).parent.parent.parent / ".env"
INPUT_CSV = Path(__file__).parent.parent.parent / "pinterest_pins.csv"
OUTPUT_CSV = Path(__file__).parent.parent.parent / "pinterest_bulk_16_2.csv"
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

# Pinterest board name
PINTEREST_BOARD = "Beyond Borders: Rare Scapes & Flora"


def load_env():
    """Load environment variables from .env file."""
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value.strip('"')


def load_prompt(prompt_name):
    """Load a prompt template from the prompts folder."""
    prompt_path = PROMPTS_DIR / f"{prompt_name}.txt"
    with open(prompt_path) as f:
        return f.read()


def setup_gemini():
    """Configure Gemini API."""
    import google.generativeai as genai
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    return genai.GenerativeModel('gemini-2.0-flash')


def generate_keywords(model, description, prompt_template):
    """Generate SEO keywords for a description using Gemini."""
    prompt = prompt_template.replace("{description}", description)
    response = model.generate_content(prompt)
    return response.text.strip()


def generate_new_title(model, description, prompt_template):
    """Generate a new SEO-optimized title using Gemini."""
    prompt = prompt_template.replace("[INSERT BUNDLE DESCRIPTION HERE]", description)
    response = model.generate_content(prompt)
    return response.text.strip()


def generate_publish_dates(num_rows, start_date=None):
    """Generate daily publish dates starting from tomorrow."""
    if start_date is None:
        start_date = datetime.now() + timedelta(days=1)

    dates = []
    current_date = start_date
    for _ in range(num_rows):
        dates.append(current_date.strftime("%Y-%m-%d"))
        current_date += timedelta(days=1)
    return dates


def fix_duplicate_titles(df, model, title_prompt):
    """Find and fix duplicate titles using Gemini."""
    duplicates = df[df.duplicated(subset=['Title'], keep='first')]

    if len(duplicates) == 0:
        print("No duplicate titles found.")
        return df

    print(f"\nFixing {len(duplicates)} duplicate titles...")

    for idx in duplicates.index:
        row = df.loc[idx]
        old_title = row['Title']
        description = row['Description']

        print(f"  Row {idx+1}: \"{old_title[:50]}...\" -> ", end="")

        new_title = generate_new_title(model, description, title_prompt)

        # Ensure under 100 chars
        if len(new_title) > 100:
            new_title = new_title[:97] + "..."

        df.at[idx, 'Title'] = new_title
        print(f"\"{new_title[:50]}...\"")
        time.sleep(0.5)

    return df


def main():
    print("=" * 60)
    print("Pinterest Bulk CSV Generator")
    print("=" * 60)

    # Load environment
    print("\nLoading environment...")
    load_env()

    # Load input CSV
    print(f"\nLoading pins from {INPUT_CSV}...")
    pins_df = pd.read_csv(INPUT_CSV)
    print(f"Loaded {len(pins_df)} pins.")

    # Create bulk upload dataframe
    print("\nCreating bulk upload format...")
    bulk_df = pd.DataFrame({
        "Title": pins_df["title"],
        "Media URL": pins_df["cloudinary_url"],
        "Pinterest board": PINTEREST_BOARD,
        "Thumbnail": "",
        "Description": pins_df["description"],
        "Link": pins_df["link"],
        "Publish date": generate_publish_dates(len(pins_df)),
        "Keywords": "",
    })

    # Setup Gemini for keyword generation
    print("\nSetting up Gemini API...")
    model = setup_gemini()

    # Load prompts
    keywords_prompt = load_prompt("pinterest_keywords_prompt")
    title_prompt = load_prompt("pinterest_title_prompt")

    # Generate keywords
    print("\nGenerating keywords for each pin...")
    keywords_list = []
    for i, row in bulk_df.iterrows():
        description = row['Description']
        print(f"  Processing {i+1}/{len(bulk_df)}: {row['Title'][:40]}...", end=" ")

        keywords = generate_keywords(model, description, keywords_prompt)
        keywords_list.append(keywords)
        print("Done")
        time.sleep(0.5)

    bulk_df['Keywords'] = keywords_list

    # Fix duplicate titles
    bulk_df = fix_duplicate_titles(bulk_df, model, title_prompt)

    # Verify all titles are unique
    duplicates = bulk_df[bulk_df.duplicated(subset=['Title'], keep=False)]
    if len(duplicates) > 0:
        print(f"\nWARNING: {len(duplicates)} duplicate titles remain!")
    else:
        print("\nAll titles are unique.")

    # Save to CSV
    bulk_df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nSaved {len(bulk_df)} rows to {OUTPUT_CSV}")

    # Summary
    print("\n--- Summary ---")
    print(f"Total pins: {len(bulk_df)}")
    print(f"Pinterest board: {PINTEREST_BOARD}")
    print(f"Date range: {bulk_df['Publish date'].iloc[0]} to {bulk_df['Publish date'].iloc[-1]}")

    return bulk_df


if __name__ == "__main__":
    main()
