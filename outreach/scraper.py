import requests
import trafilatura
from bs4 import BeautifulSoup
from . import config

def scrape_website(url):
    """
    Fetches the website content and extracts clean, readable text.
    Uses trafilatura with a BeautifulSoup fallback for robust text extraction.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        html_content = response.text

        # Try trafilatura first
        text = trafilatura.extract(html_content, include_comments=False, include_tables=True)
        
        # Fallback to BeautifulSoup if trafilatura fails or returns too little text
        if not text or len(text) < 200:
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Remove scripts and styles
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
                
            text = soup.get_text(separator=' ', strip=True)
            
        if not text:
            return "Could not extract meaningful text from the website."
            
        return text[:config.MAX_SCRAPE_LENGTH]
        
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return f"Error scraping website: {e}"
