from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())

    def test_add_rejects_an_empty_title(self):
        result = self.shelf("add", "", "Frank Herbert")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertTrue(result.stderr.endswith(
            "shelf add: error: title must not be empty\n"
        ), result.stderr)
        self.assertFalse(self.shelf_path.exists())

    def test_add_rejects_a_whitespace_only_title(self):
        result = self.shelf("add", " \t\n ", "Frank Herbert")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertTrue(result.stderr.endswith(
            "shelf add: error: title must not be empty\n"
        ), result.stderr)
        self.assertFalse(self.shelf_path.exists())

    def test_add_rejects_an_unknown_status(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--status", "finished")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertTrue(result.stderr.endswith(
            "shelf add: error: unknown status 'finished' (use to-read, reading or done)\n"
        ), result.stderr)
        self.assertFalse(self.shelf_path.exists())


class ListCommandTest(ShelfTestCase):
    def test_list_filters_each_status_preserving_format_and_order(self):
        for status in ("reading", "done", "to-read", "reading", "to-read", "done"):
            self.shelf("add", "Dune", "Frank Herbert", "--status", status)
        original_data = self.shelf_path.read_bytes()

        for status, ids in (("to-read", (3, 5)), ("reading", (1, 4)), ("done", (2, 6))):
            with self.subTest(status=status):
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(result.stdout.splitlines(), [
                    f"#{book_id} [{status}] Dune by Frank Herbert" for book_id in ids
                ])
                self.assertEqual(self.shelf_path.read_bytes(), original_data)

    def test_no_matching_books_reports_the_requested_status(self):
        for status in ("to-read", "reading", "done"):
            with self.subTest(status=status):
                other_status = "done" if status != "done" else "reading"
                self.shelf("add", "Dune", "Frank Herbert", "--status", other_status)
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, f"No books with status {status}.\n")
                self.assertEqual(result.stderr, "")
                self.shelf_path.unlink()

    def test_filtering_an_empty_shelf_reports_no_matches(self):
        for status in ("to-read", "reading", "done"):
            with self.subTest(status=status):
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, f"No books with status {status}.\n")
                self.assertEqual(result.stderr, "")

    def test_invalid_status_is_a_usage_error_listing_valid_values(self):
        result = self.shelf("list", "--status", "invalid")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid choice", result.stderr)
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)

    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
