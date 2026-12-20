from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient 
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import  trafilatura
import re
load_dotenv()
tavily=TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def web_search(query: str) -> str:
    results=tavily.search(query=query,max_results=5)

    out=[]

    for r in results['results']:
        out.append(
             f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'[:300]]}\n"
        )
        return "\n".join(out)
@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content from a URL.
    Uses multiple extraction strategies for better reliability.
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        html = response.text

        # Strategy 1: Extract using Trafilatura
        content = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True
        )

        # Strategy 2: Extract using Readability
        if not content:
            doc = Document(html)
            summary = doc.summary()

            soup = BeautifulSoup(summary, "html.parser")
            content = soup.get_text(separator="\n", strip=True)

        # Strategy 3: Extract using BeautifulSoup
        if not content:
            soup = BeautifulSoup(html, "html.parser")

            for tag in soup([
                "script",
                "style",
                "nav",
                "footer",
                "header"
            ]):
                tag.decompose()

            content = soup.get_text(
                separator="\n",
                strip=True
            )

        if not content:
            return "Unable to extract readable content from this URL."

        return content[:12000]

    except requests.exceptions.RequestException as e:
        return f"Error fetching URL: {str(e)}"

    except Exception as e:
        return f"Error scraping URL: {str(e)}"

    

        