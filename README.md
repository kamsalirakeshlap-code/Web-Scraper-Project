# Web-Scraper-Project

A small Python internship project that collects quotes, authors, and tags from
[Quotes to Scrape](https://quotes.toscrape.com/), a website provided for web
scraping practice.

## Scraping method

The scraper uses `requests` to download each page and Beautiful Soup to parse
the HTML. It extracts the quote text, author, and tags, strips excess
whitespace, and follows the page's **Next** link until there is no next page.
Requests are separated by a one-second delay, have a timeout, and report
network failures without crashing. The results are written with Python's
`csv` module to `quotes.csv`.

## Collected rows

**Actual quote rows in the included `quotes.csv`: 100.** This count comes
from the successful live scraper run for this project; the CSV contains those
100 records, not sample or fabricated rows.

## Run

```powershell
python -m pip install -r requirements.txt
python scraper.py
```

The program prints the number of records, unique authors, most frequently
quoted author, and most common tag when records are available.

## Test

```powershell
python -m unittest -v
```

The pagination test uses local HTML fixtures to verify that the scraper
follows a Next link and stops after the last page. The included CSV row count
reflects the actual live run.
