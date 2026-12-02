# price-scraper

A small command line tool that reads book listings from
[books.toscrape.com](https://books.toscrape.com), a public sandbox for practising
web scraping, and saves them to a formatted Excel workbook.

## Features

- Reads any number of listing pages and follows the "next" link automatically
- Collects title, price, star rating, availability and product URL for every book
- Retries failed requests with backoff and waits between pages, so the site is not hammered
- Excel report with a styled header, frozen top row, filters, column widths and £ formatting
- Summary sheet with the book count, average, lowest and highest price, and books per rating
- `--compare` adds a **Price change** column against an earlier report, matched by product URL
- Parsing is kept separate from networking, so the test suite runs offline against saved HTML

## Installation

Python 3.10 or newer is required.

```bash
git clone https://github.com/<your-user>/price-scraper.git
cd price-scraper
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Read the first page and write `books_report.xlsx` to the current folder:

```bash
python -m scraper
```

Read five pages, wait two seconds between requests, and choose the output file:

```bash
python -m scraper --pages 5 --delay 2 --output books_today.xlsx
```

Compare with an earlier export to see which prices moved:

```bash
python -m scraper --pages 5 --compare books_last_week.xlsx --output books_today.xlsx
```

All options:

| Option | Default | Description |
| --- | --- | --- |
| `--pages N` | `1` | Number of listing pages to read (the site has 50) |
| `--output`, `-o` | `books_report.xlsx` | Path of the workbook to write |
| `--delay SECONDS` | `1.0` | Pause between requests |
| `--compare FILE` | none | Earlier report to compare prices with |
| `-v`, `--verbose` | off | Log every request |

## Sample output

The table below is taken from the saved listing fixture. The full workbook is in
[`examples/sample_report.xlsx`](examples/sample_report.xlsx).

| Title | Price (£) | Rating | Availability |
| --- | ---: | :---: | --- |
| A Light in the Attic | 51.77 | 3 | In stock (22 available) |
| Tipping the Velvet | 53.74 | 1 | In stock (20 available) |
| Soumission | 50.10 | 1 | In stock (20 available) |
| Sharp Objects | 47.82 | 4 | In stock (20 available) |
| Sapiens: A Brief History of Humankind | 54.23 | 5 | In stock (20 available) |

The Summary sheet for the 30 books in the sample reports an average price of £33.99,
a lowest price of £10.56 and a highest price of £57.25.

## Offline demo

The tests and the sample workbook use saved copies of the listing pages in
`tests/fixtures/`, so they run without network access:

```bash
python examples/make_sample.py   # rewrites examples/sample_report.xlsx
python -m pytest -q
```

## Project structure

```
price-scraper/
├── scraper/
│   ├── __init__.py
│   ├── __main__.py      # entry point for python -m scraper
│   ├── cli.py           # argument parsing and main flow
│   ├── fetch.py         # requests session, retries, polite delay, page crawling
│   ├── parse.py         # pure HTML parsing: books, prices, ratings, next link
│   ├── export.py        # Excel writer and summary statistics
│   └── compare.py       # reads an earlier report and computes price changes
├── tests/
│   ├── fixtures/        # saved listing pages used by the tests
│   ├── test_parse.py
│   ├── test_crawl.py
│   ├── test_export.py
│   └── test_compare.py
├── examples/
│   ├── make_sample.py
│   └── sample_report.xlsx
├── requirements.txt
├── LICENSE
└── README.md
```

## License

Released under the MIT License. See [LICENSE](LICENSE).
