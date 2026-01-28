import time
import requests
import urllib.robotparser as robotparser
from bs4 import BeautifulSoup
from typing import List, Dict

BASE_URL = "https://pureportal.coventry.ac.uk"
ORG_URL = (
    "https://pureportal.coventry.ac.uk/en/organisations/"
    "ics-research-centre-for-computational-science-and-mathematical-mo"
)

HEADERS = {
    "User-Agent": "CoventryScholarBot/1.0 (Academic Project)"
}

CRAWL_DELAY = 3  # seconds


# ---------------- ROBOTS.TXT ---------------- #

rp = robotparser.RobotFileParser()
rp.set_url(f"{BASE_URL}/robots.txt")
rp.read()


def can_fetch(url: str) -> bool:
    return rp.can_fetch(HEADERS["User-Agent"], url)


# ---------------- FETCHER ---------------- #

def fetch_page(url: str) -> str:
    if not can_fetch(url):
        print(f"[BLOCKED BY ROBOTS] {url}")
        return ""

    time.sleep(CRAWL_DELAY)

    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return response.text


# ---------------- CRAWLING LOGIC ---------------- #

def get_author_profiles() -> List[str]:
    """
    Crawl organisation page and extract author profile URLs.
    """
    print("[INFO] Crawling organisation page...")
    html = fetch_page(ORG_URL)
    soup = BeautifulSoup(html, "html.parser")

    profile_links = set()

    for link in soup.select("a[href*='/en/persons/']"):
        profile_links.add(BASE_URL + link["href"])

    print(f"[INFO] Found {len(profile_links)} author profiles")
    return list(profile_links)


def get_publications_from_profile(profile_url: str) -> List[Dict]:
    """
    Crawl an author's profile page and extract publications.
    """
    print(f"[INFO] Crawling profile: {profile_url}")
    html = fetch_page(profile_url)
    soup = BeautifulSoup(html, "html.parser")

    publications = []

    for pub in soup.select("div.result-container"):
        title_tag = pub.select_one("h3")
        year_tag = pub.select_one("span.date")
        link_tag = pub.select_one("a")

        if not title_tag or not link_tag:
            continue

        publication = {
            "title": title_tag.get_text(strip=True),
            "authors": None,  # Optional (can be expanded later)
            "year": int(year_tag.get_text(strip=True)) if year_tag else None,
            "publication_url": BASE_URL + link_tag["href"],
            "author_profile_url": profile_url
        }

        publications.append(publication)

    print(f"[INFO] Found {len(publications)} publications")
    return publications


def crawl_all_publications() -> List[Dict]:
    """
    Main crawler function.
    """
    all_publications = []
    profiles = get_author_profiles()

    for profile in profiles:
        try:
            pubs = get_publications_from_profile(profile)
            all_publications.extend(pubs)
        except Exception as e:
            print(f"[ERROR] Failed to crawl {profile}: {e}")

    print(f"[INFO] Total publications collected: {len(all_publications)}")
    return all_publications
