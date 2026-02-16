"""
Step 1: Fetch All Products from Gumroad Shop

Fetches all products from your Gumroad shop using the API and exports them to `products.csv`.

SETUP:
1. Add your Gumroad access token to the .env file:
   GUMROAD_ACCESS_TOKEN=your_access_token_here

2. Generate token at: Gumroad Settings > Advanced > Applications > Create Application > Generate Access Token

OUTPUT: products.csv with columns:
    - title, price, product_url, product_url_clean, display_photo, preview_photo
"""

import requests
import pandas as pd
from dotenv import load_dotenv
import os
from pathlib import Path

# Configuration
ENV_PATH = Path(__file__).parent.parent.parent / ".env"
OUTPUT_PATH = Path(__file__).parent.parent.parent / "products.csv"
GUMROAD_API_URL = "https://api.gumroad.com/v2/products"


def load_access_token():
    """Load Gumroad access token from .env file."""
    load_dotenv(ENV_PATH)
    token = os.getenv("GUMROAD_ACCESS_TOKEN")
    if not token or token == "your_access_token_here":
        raise ValueError("Set your GUMROAD_ACCESS_TOKEN in the .env file")
    return token


def fetch_products(access_token):
    """Fetch all products from Gumroad API."""
    response = requests.get(
        GUMROAD_API_URL,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    response.raise_for_status()

    data = response.json()
    if not data.get("success"):
        raise RuntimeError(f"API request failed: {data}")

    return data["products"]


def process_products(raw_products):
    """Process raw product data into a clean dataframe."""
    products = []
    for p in raw_products:
        url = p["short_url"]
        products.append({
            "title": p["name"],
            "price": p["formatted_price"],
            "product_url": url,
            "product_url_clean": url.removeprefix("https://"),
            "display_photo": p.get("thumbnail_url", ""),
            "preview_photo": p.get("preview_url", ""),
        })
    return pd.DataFrame(products)


def verify_urls(df):
    """Verify each product URL is reachable."""
    print("Verifying product URLs...")
    broken = []
    for _, row in df.iterrows():
        try:
            r = requests.head(row["product_url"], allow_redirects=True, timeout=5)
            status = r.status_code
        except requests.RequestException as e:
            status = str(e)
        if status != 200:
            broken.append((row["title"], row["product_url"], status))
            print(f"  BROKEN ({status}): {row['product_url']}")

    if broken:
        print(f"\n{len(broken)} broken URL(s) found!")
    else:
        print(f"All {len(df)} URLs are valid.")
    return broken


def main():
    print("=" * 60)
    print("Gumroad Shop Product Fetcher")
    print("=" * 60)

    # Load access token
    print("\nLoading access token...")
    access_token = load_access_token()
    print("Access token loaded.")

    # Fetch products
    print("\nFetching products from Gumroad API...")
    raw_products = fetch_products(access_token)
    print(f"Fetched {len(raw_products)} products.")

    # Process into dataframe
    df = process_products(raw_products)

    # Verify URLs
    verify_urls(df)

    # Save to CSV
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved {len(df)} products to {OUTPUT_PATH}")

    return df


if __name__ == "__main__":
    main()
