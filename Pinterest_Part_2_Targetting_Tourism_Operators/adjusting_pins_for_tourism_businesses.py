"""
Pinterest Tourism Pin - Centered Text Box Design
Full-bleed image with centered text box + brand box below

Generates Pinterest pins targeting small tourism businesses.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import pandas as pd

# Canvas (1:1 ratio)
PIN_WIDTH = 1080
PIN_HEIGHT = 1080

# Colors
NAVY = (14, 42, 71)           # #0E2A47
WHITE = (255, 255, 255)

# Fonts
FONT_TITLE = "/System/Library/Fonts/Supplemental/Futura.ttc"
FONT_BODY = "/System/Library/Fonts/Supplemental/Avenir.ttc"


def load_local_image(path):
    """Load image from local path."""
    return Image.open(path)


def create_pin_design(img, bundle_title, image_count):
    """Create a Pinterest pin with centered text box."""

    # Resize image to CONTAIN (fit within canvas, maintain complete frame)
    if img.mode != "RGB":
        img = img.convert("RGB")

    img_ratio = img.width / img.height
    target_ratio = PIN_WIDTH / PIN_HEIGHT

    # CONTAIN: Scale to fit entirely within canvas (no cropping)
    if img_ratio > target_ratio:
        # Image is wider - fit to width
        new_width = PIN_WIDTH
        new_height = int(PIN_WIDTH / img_ratio)
    else:
        # Image is taller - fit to height
        new_height = PIN_HEIGHT
        new_width = int(PIN_HEIGHT * img_ratio)

    img = img.resize((new_width, new_height), Image.LANCZOS)

    # Create canvas with dark background and center the image
    canvas = Image.new("RGB", (PIN_WIDTH, PIN_HEIGHT), (15, 15, 15))
    paste_x = (PIN_WIDTH - new_width) // 2
    paste_y = (PIN_HEIGHT - new_height) // 2
    canvas.paste(img, (paste_x, paste_y))
    draw = ImageDraw.Draw(canvas)

    # Load fonts
    try:
        font_title = ImageFont.truetype(FONT_TITLE, 58)
        font_line1 = ImageFont.truetype(FONT_BODY, 34)
        font_line2 = ImageFont.truetype(FONT_BODY, 30)
        font_brand = ImageFont.truetype(FONT_BODY, 26)
    except Exception as e:
        print(f"Font error: {e}")
        font_title = ImageFont.load_default()
        font_line1 = font_title
        font_line2 = font_title
        font_brand = font_title

    # Text content
    title_text = bundle_title.upper()
    line1 = "Professional Photography for Travel Brands"
    line2 = f"{int(image_count)} high-res images • ready to use for tourism marketing"
    brand_text = "Meiruv Photography"

    # Wrap title if too long (max width = PIN_WIDTH - 120 for padding)
    max_title_width = PIN_WIDTH - 120
    bbox_test = draw.textbbox((0, 0), title_text, font=font_title)
    title_width_test = bbox_test[2] - bbox_test[0]

    if title_width_test > max_title_width:
        # Split title into two lines
        words = title_text.split()
        mid = len(words) // 2
        title_line1 = ' '.join(words[:mid])
        title_line2 = ' '.join(words[mid:])
        title_text = title_line1 + '\n' + title_line2

    # Measure text
    bbox_title = draw.textbbox((0, 0), title_text, font=font_title)
    bbox_line1 = draw.textbbox((0, 0), line1, font=font_line1)
    bbox_line2 = draw.textbbox((0, 0), line2, font=font_line2)
    bbox_brand = draw.textbbox((0, 0), brand_text, font=font_brand)

    title_w = bbox_title[2] - bbox_title[0]
    title_h = bbox_title[3] - bbox_title[1]
    line1_w = bbox_line1[2] - bbox_line1[0]
    line1_h = bbox_line1[3] - bbox_line1[1]
    line2_w = bbox_line2[2] - bbox_line2[0]
    line2_h = bbox_line2[3] - bbox_line2[1]
    brand_w = bbox_brand[2] - bbox_brand[0]
    brand_h = bbox_brand[3] - bbox_brand[1]

    # === MAIN TEXT BOX (centered) ===
    box_padding_x = 55
    box_padding_y = 35   # Generous padding top/bottom
    line_gap_title = 24  # Gap after title
    line_gap_body = 18   # Gap between body lines

    main_box_content_h = title_h + line_gap_title + line1_h + line_gap_body + line2_h
    main_box_content_w = max(title_w, line1_w, line2_w)

    main_box_w = main_box_content_w + box_padding_x * 2
    main_box_h = main_box_content_h + box_padding_y * 2

    main_box_x = (PIN_WIDTH - main_box_w) // 2
    main_box_y = (PIN_HEIGHT - main_box_h) // 2  # Centered

    # Draw main box
    draw.rounded_rectangle(
        [main_box_x, main_box_y, main_box_x + main_box_w, main_box_y + main_box_h],
        radius=20,
        fill=NAVY
    )

    # Draw text in main box
    text_y = main_box_y + box_padding_y

    # Title (centered, supports multiline)
    draw.multiline_text(
        (PIN_WIDTH // 2, text_y),
        title_text,
        fill=WHITE,
        font=font_title,
        anchor="ma",  # middle-ascender anchor for center alignment
        align="center"  # center each line horizontally
    )
    text_y += title_h + line_gap_title

    # Line 1
    draw.text(
        ((PIN_WIDTH - line1_w) // 2, text_y),
        line1,
        fill=WHITE,
        font=font_line1
    )
    text_y += line1_h + line_gap_body

    # Line 2
    draw.text(
        ((PIN_WIDTH - line2_w) // 2, text_y),
        line2,
        fill=WHITE,
        font=font_line2
    )

    # === BRAND BOX (below main box) ===
    brand_padding_x = 28
    brand_padding_y = 12

    brand_box_w = brand_w + brand_padding_x * 2
    brand_box_h = brand_h + brand_padding_y * 2

    brand_box_x = (PIN_WIDTH - brand_box_w) // 2
    # Position brand box lower in the photo (closer to bottom)
    brand_box_y = PIN_HEIGHT - brand_box_h - 50

    # Draw brand box (navy pill with white text)
    draw.rounded_rectangle(
        [brand_box_x, brand_box_y, brand_box_x + brand_box_w, brand_box_y + brand_box_h],
        radius=brand_box_h // 2,
        fill=NAVY
    )

    # Draw brand text
    draw.text(
        (brand_box_x + brand_padding_x, brand_box_y + brand_padding_y - 2),
        brand_text,
        fill=WHITE,
        font=font_brand
    )

    return canvas


def main():
    print("=" * 60)
    print("Pinterest Tourism Pin - Batch Generation")
    print("=" * 60)

    # Setup paths
    base_dir = Path(__file__).parent
    csv_path = base_dir / "product_details_after_manual_edits.csv"
    photos_dir = base_dir / "original_photos"
    output_dir = base_dir / "pinterest_images_for_tourism_businesses"
    output_dir.mkdir(exist_ok=True)

    # Load CSV
    df = pd.read_csv(csv_path)
    print(f"\nFound {len(df)} products in CSV")

    success_count = 0
    skip_count = 0

    for i, row in df.iterrows():
        bundle_title = row['Short Title']
        image_count = row['num_photos']

        # Extract slug from product URL
        url = row['product_url_clean']
        slug = url.split('/')[-1] if '/' in url else url

        # Find matching image
        img_path = photos_dir / f"{slug}.jpg"

        if not img_path.exists():
            print(f"[SKIP] {bundle_title} - image not found: {slug}.jpg")
            skip_count += 1
            continue

        try:
            img = load_local_image(img_path)
            result = create_pin_design(img, bundle_title, image_count)

            output_path = output_dir / f"{slug}.jpg"
            result.save(output_path, quality=95)
            print(f"[OK] {bundle_title} -> {slug}.jpg")
            success_count += 1
        except Exception as e:
            print(f"[ERROR] {bundle_title}: {e}")
            skip_count += 1

    print(f"\n{'=' * 60}")
    print(f"Done! Generated {success_count} images, skipped {skip_count}")
    print(f"Output folder: {output_dir}")


if __name__ == "__main__":
    main()
