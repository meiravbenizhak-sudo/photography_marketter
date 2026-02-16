# Pinterest Marketing Automation - Part 1

This repository contains a complete pipeline for automating Pinterest marketing for a Gumroad photography shop. It fetches product data, generates Pinterest-ready images, uploads to Cloudinary, and creates bulk upload CSVs with AI-generated keywords.

## Table of Contents

1. [Overview](#overview)
2. [Setup](#setup)
3. [Pipeline Steps](#pipeline-steps)
4. [Scripts](#scripts)
5. [Prompts](#prompts)
6. [Output Files](#output-files)

---

## Overview

The pipeline transforms Gumroad shop products into Pinterest pins through these stages:

```
Gumroad API → Product Data → Pinterest Images → Cloudinary URLs → Pinterest CSV
```

**Key Features:**
- Automated product fetching from Gumroad API
- Pinterest-optimized image generation (1800x1800 square format)
- Cloudinary CDN upload for reliable image hosting
- AI-powered keyword generation using Gemini API
- Bulk upload CSV for Pinterest scheduler
- Selenium automation for posting pins

---

## Setup

### Prerequisites

```bash
pip install requests pandas pillow beautifulsoup4 python-dotenv cloudinary google-generativeai selenium webdriver-manager
```

### Environment Variables

Create a `.env` file in the project root with:

```env
# Gumroad API (required for Steps 1-2)
GUMROAD_ACCESS_TOKEN=your_gumroad_token

# Cloudinary (required for Step 5)
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# Gemini API (required for Step 6)
GEMINI_API_KEY=your_gemini_api_key
```

**Getting API Keys:**
- **Gumroad:** Settings > Advanced > Applications > Create Application > Generate Access Token
- **Cloudinary:** Dashboard > Account Details
- **Gemini:** https://makersuite.google.com/app/apikey

---

## Pipeline Steps

### Step 1: Fetch Products from Gumroad
**Script:** [`scripts/01_fetch_gumroad_products.py`](scripts/01_fetch_gumroad_products.py)

Fetches all products from your Gumroad shop via the API.

**Output:** `products.csv`
- title, price, product_url, display_photo, preview_photo

---

### Step 2: Extract Product Details
**Script:** [`scripts/02_fetch_product_details.py`](scripts/02_fetch_product_details.py)

Extracts detailed information from each product:
- Converts HTML descriptions to plain text
- Extracts proposed usage patterns
- Counts number of photos in each bundle

**Output:** `product_details.csv`
- title, description, proposed_usage, num_photos, display_photo

---

### Step 3: Generate Pinterest Images
**Script:** [`scripts/03_generate_pinterest_images.py`](scripts/03_generate_pinterest_images.py)

Creates Pinterest-optimized images with overlay:
- 1800x1800 pixels (1:1 square format)
- Navy-bordered white box with text
- Baskerville font for elegant typography
- Dynamic title sizing to fit content
- Photo count pill badge

**Input:** `product_details_after_manual_edits.csv` (requires manual "Short Title" column)

**Output:** `pinterest_images_final/` folder with JPG images

---

### Step 4: Generate Pinterest Pins CSV
**Script:** [`scripts/04_generate_pinterest_pins_csv.py`](scripts/04_generate_pinterest_pins_csv.py)

Creates the base Pinterest pins data file with:
- Pin titles formatted as: `{Short Title} — {N}-Photo Stock Bundle for Creators`
- Marketing descriptions with hook, details, and use cases
- Product links

**Output:** `pinterest_pins.csv`
- image, title, description, link

---

### Step 5: Upload to Cloudinary
**Script:** [`scripts/05_upload_to_cloudinary.py`](scripts/05_upload_to_cloudinary.py)

Uploads all generated Pinterest images to Cloudinary CDN for reliable hosting.

**Output:** Updates `pinterest_pins.csv` with:
- cloudinary_url (public CDN URL for each image)
- posted (tracking column, initialized to False)

---

### Step 6: Generate Bulk Upload CSV
**Script:** [`scripts/06_generate_bulk_csv.py`](scripts/06_generate_bulk_csv.py)

Creates a CSV formatted for Pinterest's bulk upload scheduler:
- Generates SEO-optimized keywords using Gemini AI
- Creates daily publish schedule starting from tomorrow
- Fixes duplicate titles automatically

**Prompts Used:**
- [`prompts/pinterest_keywords_prompt.txt`](prompts/pinterest_keywords_prompt.txt) - SEO keyword generation
- [`prompts/pinterest_title_prompt.txt`](prompts/pinterest_title_prompt.txt) - Title regeneration for duplicates

**Output:** `pinterest_bulk_16_2.csv`
- Title, Media URL, Pinterest board, Thumbnail, Description, Link, Publish date, Keywords

---

### Step 7: Post Pins via Selenium (Optional)
**Script:** [`scripts/07_pinterest_poster.py`](scripts/07_pinterest_poster.py)

Automated posting using Selenium with your logged-in Chrome profile.

**Usage:**
1. Close all Chrome windows
2. Run the script
3. Script uses your existing Pinterest login session
4. Posts one pin at a time and marks as posted in CSV

---

## Scripts

| Script | Description | Input | Output |
|--------|-------------|-------|--------|
| [`01_fetch_gumroad_products.py`](scripts/01_fetch_gumroad_products.py) | Fetch products from Gumroad API | Gumroad API | `products.csv` |
| [`02_fetch_product_details.py`](scripts/02_fetch_product_details.py) | Extract detailed product info | Gumroad API | `product_details.csv` |
| [`03_generate_pinterest_images.py`](scripts/03_generate_pinterest_images.py) | Generate Pinterest images with overlay | `product_details_after_manual_edits.csv` | `pinterest_images_final/` |
| [`04_generate_pinterest_pins_csv.py`](scripts/04_generate_pinterest_pins_csv.py) | Generate pins data CSV | `product_details_after_manual_edits.csv` | `pinterest_pins.csv` |
| [`05_upload_to_cloudinary.py`](scripts/05_upload_to_cloudinary.py) | Upload images to Cloudinary | `pinterest_pins.csv` + images | Updated `pinterest_pins.csv` |
| [`06_generate_bulk_csv.py`](scripts/06_generate_bulk_csv.py) | Generate bulk upload CSV with AI keywords | `pinterest_pins.csv` | `pinterest_bulk_16_2.csv` |
| [`07_pinterest_poster.py`](scripts/07_pinterest_poster.py) | Post pins via Selenium automation | `pinterest_pins.csv` | Updates posted status |

---

## Prompts

### Keywords Prompt
**File:** [`prompts/pinterest_keywords_prompt.txt`](prompts/pinterest_keywords_prompt.txt)

Generates 10 SEO-optimized keywords/hashtags per pin using Gemini AI. Covers:
- Location keywords
- Style keywords
- Usage keywords
- Subject matter keywords

### Title Prompt
**File:** [`prompts/pinterest_title_prompt.txt`](prompts/pinterest_title_prompt.txt)

Generates SEO/AIO-optimized titles (max 100 chars) for:
- Resolving duplicate titles
- Creating search-friendly titles
- Appealing to tourism businesses, designers, and creators

### Description Prompt
**File:** [`prompts/pinterest_description_prompt.txt`](prompts/pinterest_description_prompt.txt)

Template for generating pin descriptions with:
- Hook (first sentence)
- Details (photo count, license)
- Use cases (up to 3)

---

## Output Files

| File | Description |
|------|-------------|
| `products.csv` | Basic product list from Gumroad |
| `product_details.csv` | Detailed product info with descriptions |
| `product_details_after_manual_edits.csv` | Product details with manual Short Title column |
| `pinterest_images_final/` | Generated Pinterest images (1800x1800 JPG) |
| `pinterest_pins.csv` | Pin data with Cloudinary URLs and posted status |
| `pinterest_bulk_16_2.csv` | Bulk upload CSV for Pinterest scheduler |

---

## Workflow Summary

```
1. Run 01_fetch_gumroad_products.py
   └── Creates: products.csv

2. Run 02_fetch_product_details.py
   └── Creates: product_details.csv

3. Manual Step: Add "Short Title" column to product_details.csv
   └── Save as: product_details_after_manual_edits.csv

4. Run 03_generate_pinterest_images.py
   └── Creates: pinterest_images_final/*.jpg

5. Run 04_generate_pinterest_pins_csv.py
   └── Creates: pinterest_pins.csv

6. Run 05_upload_to_cloudinary.py
   └── Updates: pinterest_pins.csv (adds cloudinary_url)

7. Run 06_generate_bulk_csv.py
   └── Creates: pinterest_bulk_16_2.csv (with AI keywords)

8. Upload pinterest_bulk_16_2.csv to Pinterest Bulk Scheduler
   └── OR run 07_pinterest_poster.py for automated posting
```

---

## Notes

- **Image Format:** All Pinterest images are 1800x1800 pixels (1:1 square) for optimal display
- **Font:** Uses Baskerville (macOS system font) - update path in script if using different OS
- **API Rate Limits:** Scripts include delays to respect API rate limits
- **Manual Step Required:** After Step 2, you need to manually add a "Short Title" column before proceeding
