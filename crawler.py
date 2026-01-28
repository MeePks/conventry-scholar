import requests
from bs4 import BeautifulSoup
from typing import Optional, List
from robots import is_allowed, wait_if_needed

BASE_URL = "https://pureportal.coventry.ac.uk"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; CoventryScholarBot/1.0; +https://github.com/MeePks)"
}


def fetch_page(url: str) -> Optional[str]:
    """
    Fetch a webpage safely with robots.txt compliance
    """
    if not is_allowed(url):
        print(f"[BLOCKED BY ROBOTS] {url}")
        return None

    wait_if_needed()

    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"[ERROR] Failed to fetch {url} -> {e}")
        return None


def extract_author_profiles(org_url: str):
    """
    Extract researcher profile links from an organisation page
    """
    html = fetch_page(org_url)
    if html is None:
        return []

    soup = BeautifulSoup(html, "html.parser")
    authors = set()

    for a in soup.select('a[href^="/en/persons/"]'):
        href = a.get("href")

        # Filter out directory link
        if href and href != "/en/persons/" and len(href.split("/")) > 3:
            authors.add(BASE_URL + href)

    return sorted(authors)


def crawl_organisation(org_url: str) -> List[str]:
    """
    Entry point: crawl organisation page → get author profiles
    """
    print("[INFO] Crawling organisation page...")
    authors = extract_author_profiles(org_url)
    print(f"[INFO] Found {len(authors)} author profiles")
    return authors


if __name__ == "__main__":
    ORG_URL = (
        "https://pureportal.coventry.ac.uk/en/organisations/"
        "ics-research-centre-for-computational-science-and-mathematical-mo"
    )

    author_profiles = crawl_organisation(ORG_URL)

    for profile in author_profiles:
        print(profile)
