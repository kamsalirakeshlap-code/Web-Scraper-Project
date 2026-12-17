from contextlib import redirect_stderr
from io import StringIO
import unittest
from unittest.mock import patch

import requests

from scraper import scrape_quotes


class FakeResponse:
    def __init__(self, url: str, text: str) -> None:
        self.url = url
        self.text = text

    def raise_for_status(self) -> None:
        pass


class FakeSession:
    def __init__(self, responses: dict[str, FakeResponse]) -> None:
        self.responses = responses
        self.requested_urls: list[str] = []

    def get(self, url: str, timeout: int) -> FakeResponse:
        self.requested_urls.append(url)
        return self.responses[url]


class ScrapeQuotesTests(unittest.TestCase):
    def test_follows_next_link_and_stops_when_last_page_has_no_next(self) -> None:
        first_url = "https://quotes.toscrape.com/"
        second_url = "https://quotes.toscrape.com/page/2/"
        first_page = """
            <div class="quote">
                <span class="text">  First   quote </span>
                <small class="author"> Author One </small>
                <div class="tags"><a class="tag"> tag-one </a></div>
            </div>
            <li class="next"><a href="/page/2/">Next</a></li>
        """
        last_page = """
            <div class="quote">
                <span class="text">Second quote</span>
                <small class="author">Author Two</small>
                <div class="tags"><a class="tag">tag-two</a></div>
            </div>
        """
        session = FakeSession(
            {
                first_url: FakeResponse(first_url, first_page),
                second_url: FakeResponse(second_url, last_page),
            }
        )

        with patch("scraper.time.sleep") as sleep:
            quotes = scrape_quotes(session=session, delay_seconds=1)

        self.assertEqual(session.requested_urls, [first_url, second_url])
        self.assertEqual(len(quotes), 2)
        self.assertEqual(quotes[0], {
            "quote": "First quote",
            "author": "Author One",
            "tags": "tag-one",
        })
        sleep.assert_called_once_with(1)

    def test_network_error_returns_records_collected_so_far(self) -> None:
        class ErrorSession:
            def get(self, url: str, timeout: int) -> FakeResponse:
                raise requests.ConnectionError("offline")

        with patch("scraper.time.sleep"), redirect_stderr(StringIO()):
            quotes = scrape_quotes(session=ErrorSession(), delay_seconds=0)

        self.assertEqual(quotes, [])


if __name__ == "__main__":
    unittest.main()
