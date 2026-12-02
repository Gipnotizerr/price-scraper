"""Command line interface."""

import argparse
import logging
import sys

import requests

from scraper.compare import build_changes, load_previous_prices
from scraper.export import write_report
from scraper.fetch import Fetcher, crawl


def _positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a whole number: {value!r}")
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def _non_negative_float(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {value!r}")
    if number < 0:
        raise argparse.ArgumentTypeError("must not be negative")
    return number


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python -m scraper",
        description="Scrape book prices from books.toscrape.com into an Excel report.",
    )
    parser.add_argument(
        "--pages",
        type=_positive_int,
        default=1,
        help="number of listing pages to read (default: %(default)s)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="books_report.xlsx",
        help="path of the .xlsx file to write (default: %(default)s)",
    )
    parser.add_argument(
        "--delay",
        type=_non_negative_float,
        default=1.0,
        help="seconds to wait between requests (default: %(default)s)",
    )
    parser.add_argument(
        "--compare",
        metavar="PREVIOUS.XLSX",
        help="earlier report to compare against; adds a Price change column",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="log every request")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(message)s",
    )

    previous = None
    if args.compare:
        try:
            previous = load_previous_prices(args.compare)
        except (OSError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1

    fetcher = Fetcher(delay=args.delay)
    try:
        books = crawl(fetcher.get, max_pages=args.pages)
    except requests.RequestException as exc:
        print(f"error: could not fetch pages: {exc}", file=sys.stderr)
        return 1

    changes = build_changes(books, previous) if previous is not None else None
    write_report(books, args.output, changes=changes)
    print(f"Saved {len(books)} books to {args.output}")
    return 0
