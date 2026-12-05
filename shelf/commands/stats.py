"""shelf stats"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone

from shelf.models import STATUSES, Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("stats", help="show reading statistics")
    parser.set_defaults(handler=run)


def count_stats(books: list[Book], today: date | None = None) -> dict[str, int]:
    """Count recognized statuses and done books finished in today's UTC year.

    Unknown statuses contribute to none of the counts. The optional date is
    for callers such as tests; the command always uses the current UTC date.
    """
    if today is None:
        today = datetime.now(timezone.utc).date()
    counts = dict.fromkeys(STATUSES, 0)
    counts["finished this year"] = 0
    for book in books:
        if book.status not in STATUSES:
            continue
        counts[book.status] += 1
        if book.status == "done" and book.finished_at is not None:
            finished = datetime.fromisoformat(book.finished_at).astimezone(timezone.utc)
            if finished.year == today.year:
                counts["finished this year"] += 1
    return counts


def run(args: argparse.Namespace, store: Store) -> int:
    for label, count in count_stats(store.load()).items():
        print(f"{label}: {count}")
    return 0
