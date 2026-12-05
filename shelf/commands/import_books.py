"""shelf import FILE"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from shelf.models import Book
from shelf.store import ShelfError, Store


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "import", help="import new books from a CSV file",
        description=(
            "Import books as to-read from a UTF-8 CSV file with the header "
            "title,author. Prompt for each exact title-and-author duplicate to "
            "skip it or add another copy. Use --non-interactive to skip duplicates "
            "without prompting. No books are saved if validation fails."
        ),
    )
    parser.add_argument("file", metavar="FILE", type=Path, help="CSV file to import")
    parser.add_argument(
        "--non-interactive", action="store_true",
        help="skip exact duplicates without prompting",
    )
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    rows: list[tuple[str, str]] = []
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
                rows.append((row[0], row[1]))
    except (OSError, UnicodeError, csv.Error) as error:
        raise ShelfError(f"cannot read CSV file {args.file}: {error}") from error

    seen = {(book.title, book.author) for book in books}
    pending: list[tuple[str, str]] = []
    skipped = 0
    for title, author in rows:
        if (title, author) in seen:
            if args.non_interactive or not add_another_copy(title, author):
                skipped += 1
                continue
        seen.add((title, author))
        pending.append((title, author))

    next_id = max((book.id for book in books), default=0) + 1
    books.extend(
        Book(id=next_id + index, title=title, author=author)
        for index, (title, author) in enumerate(pending)
    )
    if pending:
        store.save(books)
    print(f"Imported {len(pending)} books. Skipped {skipped} duplicates.")
    return 0


def add_another_copy(title: str, author: str) -> bool:
    if not sys.stdin.isatty():
        raise ShelfError(
            "duplicate book requires an interactive terminal; "
            "use --non-interactive to skip duplicates; no books imported"
        )
    while True:
        try:
            choice = input(
                f"Duplicate book: {title} by {author}. "
                "[s]kip or [a]dd another copy? "
            ).strip().lower()
        except (EOFError, KeyboardInterrupt) as error:
            raise ShelfError("import cancelled; no books imported") from error
        if choice in ("s", "skip"):
            return False
        if choice in ("a", "add"):
            return True
        print("Choose 's' to skip or 'a' to add another copy.")
