import requests
import os
import hashlib
from urllib.parse import urlparse
from datetime import datetime

def get_filename_from_url(url, content_type=None):
    """Extract a filename from URL or generate one based on content type."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)

    if not filename or '.' not in filename:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        ext = {
            "image/jpeg": "jpeg",
            "image/png": "png",
            "image/gif": "gif",
            "image/webp": "webp"
        }.get(content_type, "jpg")  # default to jpg if type not known
        filename = f"image_{timestamp}.{ext}"

    return filename

def compute_sha256(content):
    """Generate SHA-256 hash of file content."""
    return hashlib.sha256(content).hexdigest()

def fetch_and_save_image(url, downloaded_hashes):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        # ---- Safety: Content-Type check ----
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url} (Content-Type: {content_type})")
            return

        # ---- Safety: Content-Length check ----
        max_size = 5 * 1024 * 1024  # 5 MB
        content_length = int(response.headers.get("Content-Length", 0))
        if content_length > max_size:
            print(f"✗ Skipped (image too large >5MB): {url}")
            return

        content = response.content
        content_hash = compute_sha256(content)

        if content_hash in downloaded_hashes:
            print(f"✓ Skipped (duplicate image content): {url}")
            return
        downloaded_hashes.add(content_hash)

        filename = get_filename_from_url(url, content_type)
        filepath = os.path.join("Fetched_Images", filename)

        if os.path.exists(filepath):
            print(f"✓ Skipped (file already exists): {filename}")
            return

        with open(filepath, 'wb') as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)

    # Get URLs from user (multiple, comma-separated)
    urls_input = input("Please enter one or more image URLs (comma-separated):\n>> ").strip()
    if not urls_input:
        print("✗ No URLs entered. Exiting.")
        return

    urls = [url.strip() for url in urls_input.split(',') if url.strip()]
    downloaded_hashes = set()

    for url in urls:
        print(f"\n🔗 Processing: {url}")
        fetch_and_save_image(url, downloaded_hashes)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
