"""
Step 4: Generate Pinterest Pins CSV

Creates pinterest_pins.csv with all data needed for each pin:
- image: path to generated Pinterest image
- title: catchy pin title for creators
- description: short marketing blurb
- link: product URL

INPUT: product_details_after_manual_edits.csv
OUTPUT: pinterest_pins.csv
"""

import pandas as pd
import re
from pathlib import Path

# Configuration
INPUT_CSV = Path(__file__).parent.parent.parent / "product_details_after_manual_edits.csv"
OUTPUT_CSV = Path(__file__).parent.parent.parent / "pinterest_pins.csv"
IMAGES_DIR = "pinterest_images_final"


def generate_pin_title(short_title, num_photos):
    """Create a Pinterest-friendly title from the short title.

    Format: "{Short Title} - {N}-Photo Stock Bundle for Creators"
    """
    return f"{short_title} — {int(num_photos)}-Photo Stock Bundle for Creators"


def generate_pin_description(description, proposed_usage, num_photos):
    """Create a concise pin description from the product's long description.

    Structure:
    1. First sentence as hook (max ~100 chars)
    2. Photo count + license info
    3. Up to 3 use cases from proposed_usage
    """
    desc = str(description)
    usage = str(proposed_usage) if pd.notna(proposed_usage) else ""

    # Extract the first sentence of the description as the hook
    first_sentence = re.split(r'(?<=[.!])\s', desc.strip())[0]
    # Trim to ~80 chars if too long
    if len(first_sentence) > 100:
        first_sentence = first_sentence[:97].rsplit(' ', 1)[0] + '...'

    # Pick a few use-cases from proposed_usage
    use_cases = ""
    if usage:
        parts = [u.strip().rstrip('.') for u in re.split(r'[,|]', usage) if u.strip()]
        # Keep only short, clean items
        parts = [p for p in parts if 3 < len(p) < 40 and '\n' not in p]
        if parts:
            use_cases = f"Perfect for {', '.join(parts[:3])}."

    n = int(num_photos)
    line = f"{first_sentence} Includes {n} high-res images with commercial license. Instant download."
    if use_cases:
        line += f" {use_cases}"

    return line


def main():
    print("=" * 60)
    print("Pinterest Pins CSV Generator")
    print("=" * 60)

    # Load product data
    print(f"\nLoading products from {INPUT_CSV}...")
    df = pd.read_csv(INPUT_CSV)
    print(f"Loaded {len(df)} products.")

    # Generate pins data
    print("\nGenerating pin data...")
    pins = []
    for _, row in df.iterrows():
        slug = row["product_url_clean"].split("/l/")[-1]
        pins.append({
            "image": f"{IMAGES_DIR}/{slug}.jpg",
            "title": generate_pin_title(row["Short Title"], row["num_photos"]),
            "description": generate_pin_description(
                row["description"], row["proposed_usage"], row["num_photos"]
            ),
            "link": f"https://{row['product_url_clean']}",
        })

    pins_df = pd.DataFrame(pins)

    # Preview
    print("\n--- Sample Pins ---")
    for i in [0, min(5, len(pins_df)-1)]:
        row = pins_df.iloc[i]
        print(f"\nPin {i}:")
        print(f"  Title: {row['title']}")
        print(f"  Description: {row['description'][:80]}...")
        print(f"  Link: {row['link']}")

    # Save to CSV
    pins_df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nSaved {len(pins_df)} pins to {OUTPUT_CSV}")

    return pins_df


if __name__ == "__main__":
    main()
