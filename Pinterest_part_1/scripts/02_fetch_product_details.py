"""
Step 2: Fetch Detailed Product Information

Fetches all products from the Gumroad API and extracts detailed info:
- description (converted from HTML to plain text)
- proposed_usage (extracted from description)
- num_photos (extracted from description)

OUTPUT: product_details.csv
"""

import requests
import pandas as pd
import re
import os
from pathlib import Path
from dotenv import load_dotenv
from bs4 import BeautifulSoup

# Configuration
ENV_PATH = Path(__file__).parent.parent.parent / ".env"
OUTPUT_PATH = Path(__file__).parent.parent.parent / "product_details.csv"
GUMROAD_API_URL = "https://api.gumroad.com/v2/products"


def load_access_token():
    """Load Gumroad access token from .env file."""
    load_dotenv(ENV_PATH)
    token = os.getenv("GUMROAD_ACCESS_TOKEN")
    if not token or token == "your_access_token_here":
        raise ValueError("Set your GUMROAD_ACCESS_TOKEN in the .env file")
    return token


def html_to_text(html):
    """Convert HTML description to plain text."""
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text(separator="\n").strip()


def extract_proposed_usage(text):
    """Extract proposed usage from description text.
    Looks for patterns like 'Use them for:', 'Perfect for', 'Ideal for', etc.
    """
    patterns = [
        r"(?:Use them for|Perfect for|Ideal for|Also highly useful for|Great for)[:\s]*(.*?)(?=\n\n|Bundle Includes|Includes:|$)",
    ]
    usages = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
        usages.extend(m.strip() for m in matches if m.strip())
    return " | ".join(usages) if usages else ""


def extract_num_photos(text):
    """Extract the number of photos from the description text."""
    patterns = [
        r"(\d+)\s*(?:high-resolution|premium-quality)?\s*(?:photos|photographs|images|JPG)",
        r"(\d+)-photo",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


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


def process_product_details(raw_products):
    """Extract detailed info from each product."""
    details = []
    for p in raw_products:
        desc_text = html_to_text(p.get("description", ""))
        product_url = p["short_url"]

        details.append({
            "title": p["name"],
            "product_url": product_url,
            "product_url_clean": product_url.removeprefix("https://"),
            "display_photo": p.get("thumbnail_url", ""),
            "preview_photo": p.get("preview_url", ""),
            "description": desc_text,
            "proposed_usage": extract_proposed_usage(desc_text),
            "num_photos": extract_num_photos(desc_text),
        })
    return pd.DataFrame(details)


def verify_urls(df):
    """Verify each URL is reachable and title words appear in the URL slug."""
    print("Verifying product URLs...")
    broken = []
    for _, row in df.iterrows():
        clean_url = row["product_url_clean"]
        test_url = "http://" + clean_url
        slug = clean_url.split("/l/")[-1].lower() if "/l/" in clean_url else ""
        title_words = [w.lower() for w in re.findall(r"[a-zA-Z]{3,}", row["title"])]
        title_match = any(w in slug for w in title_words)

        try:
            r = requests.head(test_url, allow_redirects=True, timeout=5)
            status = r.status_code
        except requests.RequestException as e:
            status = str(e)

        if status != 200:
            broken.append((row["title"], clean_url, f"HTTP {status}"))
            print(f"  BROKEN ({status}): {clean_url}")
        elif not title_match:
            print(f"  WARNING - title/URL mismatch: '{row['title'][:50]}' -> {slug}")

    if broken:
        print(f"\n{len(broken)} broken URL(s) found!")
    else:
        print(f"All {len(df)} URLs are valid.")


def main():
    print("=" * 60)
    print("Fetch Detailed Product Information")
    print("=" * 60)

    # Load access token
    print("\nLoading access token...")
    access_token = load_access_token()
    print("Access token loaded.")

    # Fetch products
    print("\nFetching products from Gumroad API...")
    raw_products = fetch_products(access_token)
    print(f"Fetched {len(raw_products)} products.")
    print(f"Available API fields: {list(raw_products[0].keys())}")

    # Process details
    print("\nExtracting detailed information...")
    df = process_product_details(raw_products)
    print(f"Processed {len(df)} products.")

    # Verify URLs
    verify_urls(df)

    # Save to CSV
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved {len(df)} products to {OUTPUT_PATH}")

    return df


if __name__ == "__main__":
    main()
