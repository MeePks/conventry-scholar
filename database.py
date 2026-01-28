import sqlite3
from typing import List, Dict

DB_NAME = "publications.db"


def get_connection():
    """
    Create and return a database connection.
    """
    return sqlite3.connect(DB_NAME)


def create_tables():
    """
    Create publications table if it does not exist.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS publications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            authors TEXT,
            year INTEGER,
            publication_url TEXT UNIQUE,
            author_profile_url TEXT
        )
    """)

    conn.commit()
    conn.close()


def insert_publication(publication: Dict):
    """
    Insert a single publication into the database.
    Duplicate publications (same URL) are ignored.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO publications
        (title, authors, year, publication_url, author_profile_url)
        VALUES (?, ?, ?, ?, ?)
    """, (
        publication.get("title"),
        publication.get("authors"),
        publication.get("year"),
        publication.get("publication_url"),
        publication.get("author_profile_url")
    ))

    conn.commit()
    conn.close()


def insert_publications(publications: List[Dict]):
    """
    Insert multiple publications.
    """
    for pub in publications:
        insert_publication(pub)


def fetch_all_publications() -> List[Dict]:
    """
    Fetch all publications from the database.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title, authors, year, publication_url, author_profile_url
        FROM publications
    """)

    rows = cursor.fetchall()
    conn.close()

    publications = []
    for row in rows:
        publications.append({
            "title": row[0],
            "authors": row[1],
            "year": row[2],
            "publication_url": row[3],
            "author_profile_url": row[4]
        })

    return publications
