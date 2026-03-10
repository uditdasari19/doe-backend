import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import uuid
from ingest_documents import ingest_document
import time

def html_to_text(html_content):
    """Convert HTML content to plain text, preserving important structure"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    
    # Get text and handle spacing
    text = soup.get_text(separator=' ', strip=True)
    
    # Clean up the text
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            # Remove duplicate lines that appear consecutively
            if not lines or line != lines[-1]:
                lines.append(line)
    
    return '\n'.join(lines)

def download_and_ingest_html(url, visited_urls=None):
    if visited_urls is None:
        visited_urls = set()
    
    # Skip if already visited
    if url in visited_urls:
        return
    visited_urls.add(url)
    
    try:
        # Send GET request
        response = requests.get(url)
        response.raise_for_status()
        
        # Convert HTML to text
        text_content = html_to_text(response.text)
        
        # Format content with metadata
        formatted_content = (
            f"Title: Lean Documentation\n"
            f"Source URL: {url}\n"
            f"Date: {time.strftime('%Y-%m-%d')}\n"
            f"Type: Documentation\n"
            f"---\n\n"
            f"{text_content}"
        )
        
        # Create file blob and ingest
        file_blob = formatted_content.encode('utf-8')
        resource_file_name = str(uuid.uuid4())
        
        try:
            ingest_document("GLOBAL", "zep_root", file_blob, "txt", resource_file_name)
            print(f"Successfully ingested: {url} -> {resource_file_name}")
        except Exception as e:
            print(f"Ingestion error for {url}: {str(e)}")
        
        # Add a small delay to prevent overwhelming the server
        time.sleep(1)
        
        # Parse HTML for links
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a')
        
        # Recursively process linked pages under the same domain
        base_url = 'https://lean-lang.org/documentation/'
        for link in links:
            href = link.get('href')
            if href:
                full_url = urljoin(url, href)
                if full_url.startswith(base_url) and full_url != url:
                    download_and_ingest_html(full_url, visited_urls)
                    
    except Exception as e:
        print(f"Error processing {url}: {str(e)}")

if __name__ == "__main__":
    base_url = 'https://lean-lang.org/documentation/'
    download_and_ingest_html(base_url)
