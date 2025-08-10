import os
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

visited = set()

def download_file(url, folder):
    local_filename = os.path.join(folder, os.path.basename(urlparse(url).path))
    if not local_filename.strip():
        return
    if not os.path.exists(local_filename):
        try:
            r = requests.get(url, timeout=10)
            r.raise_for_status()
            with open(local_filename, 'wb') as f:
                f.write(r.content)
            print(f"Downloaded: {url}")
        except Exception as e:
            print(f"Failed to download {url}: {e}")
    return local_filename

def download_page(url, output_folder, domain):
    if url in visited:
        return
    visited.add(url)

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return

    soup = BeautifulSoup(response.text, "html.parser")

    # Save HTML
    page_path = os.path.join(output_folder, urlparse(url).path.strip("/"))
    if not page_path or page_path.endswith("/"):
        page_path = os.path.join(page_path, "index.html")
    else:
        if not page_path.endswith(".html"):
            page_path += ".html"
    os.makedirs(os.path.dirname(page_path), exist_ok=True)
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(response.text)
    print(f"Saved HTML: {page_path}")

    # Download CSS
    for css in soup.find_all("link", rel="stylesheet"):
        css_url = urljoin(url, css.get("href"))
        css_folder = os.path.join(output_folder, "css")
        os.makedirs(css_folder, exist_ok=True)
        download_file(css_url, css_folder)

    # Download JS
    for js in soup.find_all("script", src=True):
        js_url = urljoin(url, js.get("src"))
        js_folder = os.path.join(output_folder, "js")
        os.makedirs(js_folder, exist_ok=True)
        download_file(js_url, js_folder)

    # Download Images
    for img in soup.find_all("img", src=True):
        img_url = urljoin(url, img.get("src"))
        img_folder = os.path.join(output_folder, "images")
        os.makedirs(img_folder, exist_ok=True)
        download_file(img_url, img_folder)

    # Find and follow internal links
    for link in soup.find_all("a", href=True):
        link_url = urljoin(url, link.get("href"))
        if urlparse(link_url).netloc == domain:
            download_page(link_url, output_folder, domain)

def download_website_recursive(start_url, output_folder="website"):
    domain = urlparse(start_url).netloc
    os.makedirs(output_folder, exist_ok=True)
    download_page(start_url, output_folder, domain)
    print("\nDownload completed for:", start_url)

# Example usage
download_website_recursive("https://example.com")
