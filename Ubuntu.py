import requests
import os
from urllib.parse import urlparse
import hashlib

def is_valid_image(response):
    """
    Check if response headers indicate a valid image.
    """
    content_type = response.headers.get("Content-Type", "").lower()
    return content_type.startswith("image/")

def generate_filename(url, response):
    """
    Generate a filename from the URL or fallback using hash.
    """
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    
    # If filename missing or no extension, generate one
    if not filename or "." not in filename:
        ext = response.headers.get("Content-Type", "").split("/")[-1] or "jpg"
        filename = f"image_{hashlib.md5(url.encode()).hexdigest()}.{ext}"
    
    return filename

def already_downloaded(filepath, content):
    """
    Check if a file with the same content already exists (prevent duplicates).
    """
    if not os.path.exists(filepath):
        return False
    
    # Compare hashes to avoid duplicates
    with open(filepath, "rb") as f:
        existing_hash = hashlib.md5(f.read()).hexdigest()
    new_hash = hashlib.md5(content).hexdigest()
    
    return existing_hash == new_hash

def fetch_images(urls):
    """
    Fetch multiple images from a list of URLs.
    """
    os.makedirs("Fetched_Images", exist_ok=True)
    
    for url in urls:
        try:
            response = requests.get(url.strip(), timeout=10)
            response.raise_for_status()
            
            if not is_valid_image(response):
                print(f"✗ Skipping {url} (not a valid image)")
                continue
            
            filename = generate_filename(url, response)
            filepath = os.path.join("Fetched_Images", filename)
            
            if already_downloaded(filepath, response.content):
                print(f"⚠ Skipping {filename} (duplicate detected)")
                continue
            
            with open(filepath, "wb") as f:
                f.write(response.content)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}\n")
        
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}\n")
        except Exception as e:
            print(f"✗ An unexpected error occurred for {url}: {e}\n")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Accept multiple URLs separated by spaces
    urls = input("Please enter one or more image URLs (separated by spaces): ").split()
    
    if not urls:
        print("✗ No URLs provided. Exiting.")
        return
    
    fetch_images(urls)
    
    print("Connection strengthened. Community enriched.\n")
    print('"A person is a person through other persons." - Ubuntu philosophy')

if __name__ == "__main__":
    main()
