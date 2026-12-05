import contextlib
import io
import json
from datetime import date, datetime, timezone
from unittest.mock import patch

from shelf.cli import main
from shelf.store import Store
from tests.support import ShelfTestCase


class StatsCommandTest(ShelfTestCase):
    def write_books(self, entries):
        records = [
            {"id": index, "title": f"Book {index}", "author": "Author",
             "status": status, "added_at": "2020-01-01T00:00:00+00:00",
             "finished_at": finished_at}
            for index, (status, finished_at) in enumerate(entries, start=1)
        ]
        self.shelf_path.write_text(json.dumps(records), encoding="utf-8")

    def test_sample_output_and_shelf_are_unchanged(self):
        self.write_books([
            ("to-read", None), ("reading", None), ("to-read", None),
            ("done", "2040-01-01T00:00:00+00:00"),
            ("done", "2040-06-10T12:00:00+00:00"),
            ("done", "2039-12-31T23:59:59+00:00"),
        ])
        original = self.shelf_path.read_bytes()
        output, errors = io.StringIO(), io.StringIO()
        with patch("shelf.cli.Store", return_value=Store(self.shelf_path)), \
                patch("shelf.commands.stats.datetime", wraps=datetime) as clock, \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            clock.now.return_value = datetime(2040, 7, 1, tzinfo=timezone.utc)
            code = main(["stats"])
        self.assertEqual(code, 0, errors.getvalue())
        self.assertEqual(errors.getvalue(), "")
        self.assertEqual(output.getvalue(),
                         "to-read: 2\nreading: 1\ndone: 3\nfinished this year: 2\n")
        self.assertEqual(self.shelf_path.read_bytes(), original)

    def test_empty_shelf_prints_four_zeros(self):
        self.write_books([])
        original = self.shelf_path.read_bytes()
        result = self.shelf("stats")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout,
                         "to-read: 0\nreading: 0\ndone: 0\nfinished this year: 0\n")
        self.assertEqual(self.shelf_path.read_bytes(), original)

    def test_missing_shelf_prints_zeros_without_creating_a_file(self):
        result = self.shelf("stats")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout,
                         "to-read: 0\nreading: 0\ndone: 0\nfinished this year: 0\n")
        self.assertFalse(self.shelf_path.exists())

    def test_stats_never_calls_save(self):
        for entries in (None, [], [("to-read", None)]):
            with self.subTest(entries=entries):
                if entries is not None:
                    self.write_books(entries)
                output = io.StringIO()
                with patch("shelf.cli.Store", return_value=Store(self.shelf_path)), \
                        patch.object(Store, "save", side_effect=AssertionError(
                            "stats must never save the shelf")) as save, \
                        contextlib.redirect_stdout(output):
                    code = main(["stats"])
                self.assertEqual(code, 0)
                self.assertEqual(output.getvalue(),
                                 f"to-read: {1 if entries else 0}\n"
                                 "reading: 0\ndone: 0\nfinished this year: 0\n")
                save.assert_not_called()

    def test_calendar_year_boundaries_are_compared_in_utc(self):
        from shelf.commands.stats import count_stats

        for year in (2000, 2040):
            with self.subTest(year=year):
                self.write_books([
                    ("done", f"{year - 1}-12-31T23:59:59+00:00"),
                    ("done", f"{year}-01-01T00:00:00+00:00"),
                    ("done", f"{year}-12-31T23:59:59+00:00"),
                    ("done", f"{year + 1}-01-01T00:00:00+00:00"),
                    ("done", f"{year}-01-01T00:30:00+01:00"),
                    ("done", f"{year - 1}-12-31T23:30:00-01:00"),
                ])
                for today in (date(year, 1, 1), date(year, 12, 31)):
                    self.assertEqual(count_stats(Store(self.shelf_path).load(), today),
                                     {"to-read": 0, "reading": 0, "done": 6,
                                      "finished this year": 3})

    def test_unknown_statuses_and_non_done_finish_dates(self):
        from shelf.commands.stats import count_stats

        self.write_books([
            ("to-read", "2040-01-01T00:00:00+00:00"),
            ("reading", "2040-01-01T00:00:00+00:00"),
            ("unknown", "2040-01-01T00:00:00+00:00"),
            ("Done", None), ("done ", None), ("done", None),
            ("done", "2040-01-01T00:00:00+00:00"),
        ])
        self.assertEqual(count_stats(Store(self.shelf_path).load(), date(2040, 6, 1)),
                         {"to-read": 1, "reading": 1, "done": 2,
                          "finished this year": 1})

    def test_book_added_directly_as_done_counts(self):
        from shelf.commands.stats import count_stats

        with patch("shelf.models.now", return_value="2040-06-01T12:00:00+00:00"):
            Store(self.shelf_path).add("Dune", "Frank Herbert", "done")
        self.assertEqual(count_stats(Store(self.shelf_path).load(), date(2040, 6, 1)),
                         {"to-read": 0, "reading": 0, "done": 1,
                          "finished this year": 1})

    def test_default_date_is_read_in_utc_at_call_time(self):
        from shelf.commands.stats import count_stats

        self.write_books([("done", "2040-12-31T23:59:59+00:00")])
        books = Store(self.shelf_path).load()
        with patch("shelf.commands.stats.datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime(2040, 12, 31, tzinfo=timezone.utc)
            self.assertEqual(count_stats(books)["finished this year"], 1)
            clock.now.return_value = datetime(2041, 1, 1, tzinfo=timezone.utc)
            self.assertEqual(count_stats(books)["finished this year"], 0)
            self.assertEqual(clock.now.call_count, 2)
            clock.now.assert_called_with(timezone.utc)
