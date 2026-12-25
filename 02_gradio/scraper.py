"""Website helpers adapted from Ed Donner's LLM Engineering exercises."""
import requests
from bs4 import BeautifulSoup


def fetch_page(url):
    """Download the HTML and parse it with BeautifulSoup."""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        raise ValueError("Unesi puni URL, uključujući https:// ili http://.")
    with requests.get(url, timeout=15, stream=True) as response:
        response.raise_for_status()
        page = response.raw.read(2_000_000, decode_content=True)
    return BeautifulSoup(page, "html.parser")


def fetch_website_contents(url):
    """Return the page title and body, limited to 2,000 characters."""
    soup = fetch_page(url)
    title = soup.title.get_text(strip=True) if soup.title else "No title found"
    text = ""
    if soup.body:
        for tag in soup.body(["script", "style", "img", "input", "noscript", "svg"]):
            tag.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    return (title + "\n\n" + text)[:2_000]


def fetch_website_links(url):
    """Return nonempty href values as written on the page."""
    soup = fetch_page(url)
    links = [link.get("href") for link in soup.find_all("a")]
    return [link for link in links if link]
