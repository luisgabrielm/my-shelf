"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from shelf.models import Book
from shelf.store import ShelfError, Store


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "import", help="import new books from a CSV file",
        description=(
            "Import books as to-read from a UTF-8 CSV file with the header "
            "title,author. Exact duplicate titles and authors currently cause "
            "an error; no books are saved if validation fails."
        ),
    )
    parser.add_argument("file", metavar="FILE", type=Path, help="CSV file to import")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    seen = {(book.title, book.author) for book in books}
    pending: list[tuple[str, str]] = []
    try:
        with args.file.open(encoding="utf-8", newline="") as source:
            reader = csv.reader(source, strict=True)
            if next(reader, None) != ["title", "author"]:
                raise ShelfError("CSV header must be title,author")
            for row in reader:
                if len(row) != 2 or not all(value.strip() for value in row):
                    raise ShelfError(
                        f"CSV line {reader.line_num}: expected a non-empty title and author"
                    )
                title, author = row
                if (title, author) in seen:
                    raise ShelfError(
                        f"CSV line {reader.line_num}: duplicate book: {title} by {author}; "
                        "no books imported"
                    )
                seen.add((title, author))
                pending.append((title, author))
    except (OSError, UnicodeError, csv.Error) as error:
        raise ShelfError(f"cannot read CSV file {args.file}: {error}") from error

    next_id = max((book.id for book in books), default=0) + 1
    books.extend(
        Book(id=next_id + index, title=title, author=author)
        for index, (title, author) in enumerate(pending)
    )
    if pending:
        store.save(books)
    print(f"Imported {len(pending)} books.")
    return 0
