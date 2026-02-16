"""
Step 3: Generate Pinterest Pin Images

Transforms product display photos into Pinterest-ready images with overlays:
- Navy bordered white box with text
- Baskerville font
- Dynamic title sizing
- 1800x1800 pixels (1:1 square format)

INPUT: product_details_after_manual_edits.csv (with Short Title column)
OUTPUT: pinterest_images_final/ folder with JPG images
"""

import pandas as pd
import requests
import re
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configuration
INPUT_CSV = Path(__file__).parent.parent.parent / "product_details_after_manual_edits.csv"
OUTPUT_DIR = Path(__file__).parent.parent.parent / "pinterest_images_final"

# Design constants
FONT_BASKERVILLE = "/System/Library/Fonts/Supplemental/Baskerville.ttc"
NAVY = (25, 42, 75)
SUB_COLOR = (70, 75, 90)
SCALE = 3  # Upscale factor for high resolution
MAX_BOX_FRAC = 0.65  # Maximum box width as fraction of image


def add_final_overlay(img, short_title, num_photos):
    """Add navy bordered white box overlay with text.

    Creates a Pinterest-style overlay with:
    - "COMMERCIAL LICENSE" subtitle
    - Short title (dynamically sized)
    - "STOCK PHOTO PACK" subtitle
    - Photo count pill
    """
    img = img.copy()
    img = img.resize((img.width * SCALE, img.height * SCALE), Image.LANCZOS)
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    w, h = img.size
    d = ImageDraw.Draw(img)

    max_title_w = int(w * MAX_BOX_FRAC)

    sub_size = w // 38
    pill_size = w // 38
    fs = ImageFont.truetype(FONT_BASKERVILLE, sub_size)
    fp = ImageFont.truetype(FONT_BASKERVILLE, pill_size)

    # Dynamically shrink title font until it fits within max width
    title_size = w // 13
    title_upper = short_title.upper()
    while title_size > sub_size:
        ft = ImageFont.truetype(FONT_BASKERVILLE, title_size)
        bbox = d.textbbox((0, 0), title_upper, font=ft)
        if (bbox[2] - bbox[0]) <= max_title_w:
            break
        title_size -= 2
    ft = ImageFont.truetype(FONT_BASKERVILLE, title_size)

    lic = "COMMERCIAL LICENSE"
    pack = "STOCK PHOTO PACK"
    pill_str = f"{int(num_photos)} PHOTOS"

    def th(text, font):
        bbox = d.textbbox((0, 0), text, font=font)
        return bbox[3] - bbox[1]

    def tw(text, font):
        bbox = d.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0]

    hl, ht, hp, hpi = th(lic, fs), th(title_upper, ft), th(pack, fs), th(pill_str, fp)
    pill_tw = tw(pill_str, fp)

    gap = int(sub_size * 0.8)
    pill_gap = int(sub_size * 1.0)
    ppx = int(pill_size * 1.8)
    ppy = int(pill_size * 0.55)
    pill_h = hpi + ppy * 2

    total_h = hl + gap + ht + gap + hp + pill_gap + pill_h
    cw = max(tw(lic, fs), tw(title_upper, ft), tw(pack, fs), pill_tw + ppx * 2)

    pad_x = int(sub_size * 1.5)
    pad_y = int(sub_size * 1.5)
    bw = cw + pad_x * 2
    bh = total_h + pad_y * 2

    bx = (w - bw) // 2
    by = (h - bh) // 2
    cx = w // 2

    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, fill=(255, 255, 252, 235))
    od.rounded_rectangle([bx, by, bx + bw, by + bh], radius=20, outline=(*NAVY, 200), width=4)
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)

    cy = by + pad_y
    d.text((cx, cy), lic, fill=SUB_COLOR, font=fs, anchor="mt")
    cy += hl + gap
    d.text((cx, cy), title_upper, fill=NAVY, font=ft, anchor="mt")
    cy += ht + gap
    d.text((cx, cy), pack, fill=SUB_COLOR, font=fs, anchor="mt")
    cy += hp + pill_gap

    pw = pill_tw + ppx * 2
    pleft = (w - pw) // 2
    d.rounded_rectangle([pleft, cy, pleft + pw, cy + pill_h], radius=pill_h // 2, fill=NAVY)
    d.text((cx, cy + pill_h // 2), pill_str, fill=(255, 255, 255), font=fp, anchor="mm")

    return img.convert("RGB")


def main():
    print("=" * 60)
    print("Pinterest Pin Image Generator")
    print("=" * 60)

    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Load product data
    print(f"\nLoading products from {INPUT_CSV}...")
    df = pd.read_csv(INPUT_CSV)
    print(f"Loaded {len(df)} products.")

    # Generate images
    print("\nGenerating Pinterest images...")
    for i, row in df.iterrows():
        print(f"Processing {i+1}/{len(df)}: {row['Short Title']}...", end=" ")

        # Download display photo
        r = requests.get(row["display_photo"], timeout=15)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content))

        # Add overlay
        result = add_final_overlay(img, row["Short Title"], row["num_photos"])

        # Save with slug as filename
        slug = row["product_url_clean"].split("/l/")[-1]
        out_path = OUTPUT_DIR / f"{slug}.jpg"
        result.save(out_path, quality=95)
        print(f"Saved: {out_path.name}")

    print(f"\nDone! {len(df)} images saved to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
