"""
Generate Pinterest descriptions for tourism business pins using Gemini API.

Reads the prompt from prompts/tourism_description_prompt.txt
Updates pinterest_bulk_tourism.csv with generated descriptions.
"""

import pandas as pd
import os
import time
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

import google.generativeai as genai

# Configuration
BASE_DIR = Path(__file__).parent
ENV_PATH = BASE_DIR / ".env"
PROMPTS_DIR = BASE_DIR / "prompts"
PROMPT_FILES = [
    "tourism_description_prompt_1.txt",
    "tourism_description_prompt_2.txt",
    "tourism_description_prompt_3.txt",
    "tourism_description_prompt_4.txt",
]
TOURISM_CSV = BASE_DIR / "pinterest_bulk_tourism.csv"
PRODUCT_CSV = BASE_DIR / "product_details_after_manual_edits.csv"


def load_env():
    """Load environment variables from .env file."""
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value.strip('"')


def load_prompts():
    """Load all prompt templates from files."""
    prompts = []
    for filename in PROMPT_FILES:
        path = PROMPTS_DIR / filename
        if path.exists():
            with open(path) as f:
                prompts.append((filename, f.read()))
        else:
            print(f"  ⚠ Warning: {filename} not found, skipping")
    return prompts


def setup_gemini():
    """Configure Gemini API and return model."""
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    return genai.GenerativeModel('gemini-2.0-flash')


def create_product_map(product_df):
    """Create mapping from slug to product row."""
    product_map = {}
    for i, row in product_df.iterrows():
        url = row['product_url_clean']
        slug = url.split('/')[-1] if '/' in url else url
        product_map[slug] = row
    return product_map


def generate_description(model, prompt_template, description, proposed_usage, num_photos, max_retries=3):
    """Generate a single description using Gemini with retry logic."""
    prompt = prompt_template.replace('{description}', description)
    prompt = prompt.replace('{proposed_usage}', proposed_usage)
    prompt = prompt.replace('{num_photos}', str(num_photos))

    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            desc = response.text.strip()
            # Remove any markdown formatting
            desc = desc.replace('**', '').replace('*', '')
            return desc
        except Exception as e:
            if '429' in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 10  # 10s, 20s, 30s
                print(f"Rate limited, waiting {wait_time}s...", end=" ")
                time.sleep(wait_time)
            else:
                raise e


def main():
    print("\n" + "=" * 60)
    print("   TOURISM DESCRIPTION GENERATOR")
    print("=" * 60)

    # Load environment
    print("\n► Loading environment...")
    load_env()

    # Load prompts
    print(f"► Loading prompts from {PROMPTS_DIR.name}/...")
    prompts = load_prompts()
    print(f"  Loaded {len(prompts)} prompt variations")

    # Setup Gemini
    print("► Configuring Gemini API...")
    model = setup_gemini()

    # Load CSVs
    print(f"► Loading CSVs...")
    tourism_df = pd.read_csv(TOURISM_CSV)
    product_df = pd.read_csv(PRODUCT_CSV)
    print(f"  Found {len(tourism_df)} tourism pins, {len(product_df)} products")

    print("\n" + "=" * 60)
    print("   GENERATING DESCRIPTIONS")
    print("=" * 60)

    # Create product map
    product_map = create_product_map(product_df)

    # Generate descriptions
    print("\nGenerating descriptions...")
    descriptions = []

    for i, row in tourism_df.iterrows():
        image_file = row['image_file']
        slug = Path(image_file).stem
        num_photos = int(row['num_photos'])

        # Get product details
        if slug not in product_map:
            print(f"[{i+1}/{len(tourism_df)}] {slug} - NOT FOUND")
            descriptions.append("")
            continue

        product = product_map[slug]
        description = product['description'] if pd.notna(product['description']) else ""
        proposed_usage = product['proposed_usage'] if pd.notna(product['proposed_usage']) else ""

        # Truncate if too long
        description = description[:1000] if len(description) > 1000 else description
        proposed_usage = proposed_usage[:500] if len(proposed_usage) > 500 else proposed_usage

        # Select prompt by cycling through available prompts
        prompt_idx = i % len(prompts)
        prompt_name, prompt_template = prompts[prompt_idx]

        print(f"\n{'─' * 60}")
        print(f"[{i+1}/{len(tourism_df)}] {row['short_title']} ({slug})")
        print(f"  Using: {prompt_name}")
        print(f"{'─' * 60}")

        try:
            desc = generate_description(
                model, prompt_template,
                description, proposed_usage, num_photos
            )
            descriptions.append(desc)
            print(f"\n{desc}\n")
            print(f"✓ Generated ({len(desc)} chars)")
        except Exception as e:
            print(f"\n✗ ERROR: {e}\n")
            descriptions.append("")

        time.sleep(1.5)  # Rate limiting - 1.5s between requests

    # Update DataFrame
    tourism_df['Description'] = descriptions

    # Save
    tourism_df.to_csv(TOURISM_CSV, index=False)

    # Summary
    success_count = sum(1 for d in descriptions if d)
    fail_count = len(descriptions) - success_count

    print("\n" + "=" * 60)
    print("   COMPLETE")
    print("=" * 60)
    print(f"\n✓ Generated: {success_count} descriptions")
    if fail_count:
        print(f"✗ Failed: {fail_count} descriptions")
    print(f"► Saved to: {TOURISM_CSV.name}\n")


if __name__ == "__main__":
    main()
