"""Scrape quotes from the Quotes to Scrape practice website."""

import csv
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


START_URL = "https://quotes.toscrape.com/"
REQUEST_DELAY_SECONDS = 1
REQUEST_TIMEOUT_SECONDS = 15
CSV_PATH = Path(__file__).with_name("quotes.csv")


def _clean_text(value: str) -> str:
    return " ".join(value.split())


def scrape_quotes(
    session: requests.Session | None = None,
    delay_seconds: float = REQUEST_DELAY_SECONDS,
) -> list[dict[str, str]]:
    """Collect quotes from each page, following the site's Next link."""
    client = session or requests.Session()
    current_url: str | None = START_URL
    visited_urls: set[str] = set()
    quotes: list[dict[str, str]] = []

    while current_url:
        if current_url in visited_urls:
            print(f"Pagination loop detected at {current_url}; stopping.", file=sys.stderr)
            break
        visited_urls.add(current_url)

        try:
            response = client.get(current_url, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
        except requests.RequestException as error:
            print(f"Network error while requesting {current_url}: {error}", file=sys.stderr)
            break

        soup = BeautifulSoup(response.text, "html.parser")
        for quote_element in soup.select(".quote"):
            text_element = quote_element.select_one(".text")
            author_element = quote_element.select_one(".author")
            if text_element is None or author_element is None:
                continue

            tags = [
                _clean_text(tag.get_text(" ", strip=True))
                for tag in quote_element.select(".tags .tag")
            ]
            quotes.append(
                {
                    "quote": _clean_text(text_element.get_text(" ", strip=True)),
                    "author": _clean_text(author_element.get_text(" ", strip=True)),
                    "tags": "|".join(tags),
                }
            )

        next_link = soup.select_one("li.next a")
        if next_link is None:
            break

        current_url = urljoin(response.url, next_link.get("href", ""))
        if current_url in visited_urls:
            print(f"Pagination loop detected at {current_url}; stopping.", file=sys.stderr)
            break
        if delay_seconds > 0:
            time.sleep(delay_seconds)

    return quotes


def save_quotes(quotes: list[dict[str, str]], output_path: Path = CSV_PATH) -> None:
    """Write scraped quotes to a UTF-8 CSV file."""
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["quote", "author", "tags"])
        writer.writeheader()
        writer.writerows(quotes)


def print_facts(quotes: list[dict[str, str]]) -> None:
    """Print three summary facts when records are available."""
    print(f"Quotes collected: {len(quotes)}")
    if not quotes:
        print("No author or tag statistics are available because no quotes were collected.")
        return

    author_counts = Counter(quote["author"] for quote in quotes)
    tag_counts = Counter(
        tag for quote in quotes for tag in quote["tags"].split("|") if tag
    )
    most_quoted_author, author_quote_count = author_counts.most_common(1)[0]
    most_common_tag, tag_count = tag_counts.most_common(1)[0]

    print(f"Unique authors: {len(author_counts)}")
    print(
        f"Most frequently quoted author: {most_quoted_author} "
        f"({author_quote_count} quotes)"
    )
    print(f"Most common tag: {most_common_tag} ({tag_count} quotes)")


def main() -> None:
    quotes = scrape_quotes()
    save_quotes(quotes)
    print_facts(quotes)
    print(f"Saved {len(quotes)} records to {CSV_PATH.name}.")


if __name__ == "__main__":
    main()
