"""
Step 5: Upload Pinterest Images to Cloudinary

Uploads all generated Pinterest images to Cloudinary and updates
pinterest_pins.csv with cloudinary_url column.

SETUP:
Add Cloudinary credentials to .env:
    CLOUDINARY_CLOUD_NAME=your_cloud_name
    CLOUDINARY_API_KEY=your_api_key
    CLOUDINARY_API_SECRET=your_api_secret

INPUT: pinterest_pins.csv (with image paths)
OUTPUT: pinterest_pins.csv (updated with cloudinary_url and posted columns)
"""

import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import cloudinary
import cloudinary.uploader

# Configuration
ENV_PATH = Path(__file__).parent.parent.parent / ".env"
CSV_PATH = Path(__file__).parent.parent.parent / "pinterest_pins.csv"
BASE_DIR = Path(__file__).parent.parent.parent


def load_cloudinary_config():
    """Load Cloudinary credentials from .env file."""
    load_dotenv(ENV_PATH)

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        raise ValueError("Missing Cloudinary credentials in .env file")

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
        secure=True,
    )
    print(f"Cloudinary configured for cloud: {cloud_name}")


def upload_images(df):
    """Upload all images to Cloudinary and return URLs."""
    cloudinary_urls = []

    for i, row in df.iterrows():
        local_path = BASE_DIR / row["image"]
        public_id = Path(local_path).stem

        print(f"Uploading {i+1}/{len(df)}: {local_path.name}...", end=" ")

        result = cloudinary.uploader.upload(
            str(local_path),
            public_id=f"pinterest_pins/{public_id}"
        )
        url = result["secure_url"]
        cloudinary_urls.append(url)
        print(f"Done -> {url}")

    return cloudinary_urls


def main():
    print("=" * 60)
    print("Cloudinary Image Uploader")
    print("=" * 60)

    # Load Cloudinary config
    print("\nConfiguring Cloudinary...")
    load_cloudinary_config()

    # Load CSV
    print(f"\nLoading pins from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded {len(df)} pins.")

    # Upload images
    print("\nUploading images to Cloudinary...")
    cloudinary_urls = upload_images(df)

    # Update dataframe
    df["cloudinary_url"] = cloudinary_urls
    df["posted"] = False

    # Save updated CSV
    df.to_csv(CSV_PATH, index=False)
    print(f"\nSaved {len(df)} pins with cloudinary_url to {CSV_PATH}")

    # Verify
    print("\n--- First row ---")
    for col in df.columns:
        print(f"{col}: {df.iloc[0][col]}")

    return df


if __name__ == "__main__":
    main()
