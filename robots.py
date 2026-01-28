import time
from urllib.parse import urlparse

CRAWL_DELAY = 5  # seconds (from robots.txt)

# Disallowed URL patterns from robots.txt
DISALLOWED_PATTERNS = [
    "format=rss",
    "export=xls"
]

_last_request_time = 0


def is_allowed(url: str) -> bool:
    """
    Manual robots.txt compliance check
    """
    parsed = urlparse(url)
    query = parsed.query.lower()

    for pattern in DISALLOWED_PATTERNS:
        if pattern in query:
            return False

    return True


def wait_if_needed():
    """
    Enforce crawl-delay
    """
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < CRAWL_DELAY:
        time.sleep(CRAWL_DELAY - elapsed)
    _last_request_time = time.time()
