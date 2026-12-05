import contextlib
import io
from unittest.mock import patch

from shelf.cli import main
from shelf.store import Store
from tests.support import ShelfTestCase


class ImportCommandTest(ShelfTestCase):
    def import_csv(self, content, *args):
        source = self.home / "books.csv"
        source.write_text(content, encoding="utf-8")
        return self.shelf("import", str(source), *args)

    def test_imports_quoted_titles_and_unicode_preserving_existing_books(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        existing = Store(self.shelf_path).load()[0].to_dict()

        result = self.import_csv('title,author\n"I, Robot",Isaac Asimov\nFicções,Jorge Luis Borges\n')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 2 books. Skipped 0 duplicates.\n")
        books = Store(self.shelf_path).load()
        self.assertEqual(books[0].to_dict(), existing)
        self.assertEqual([(b.id, b.title, b.author, b.status) for b in books[1:]], [
            (2, "I, Robot", "Isaac Asimov", "to-read"),
            (3, "Ficções", "Jorge Luis Borges", "to-read"),
        ])

    def test_invalid_csv_leaves_shelf_unchanged(self):
        self.shelf("add", "Dune", "Frank Herbert")
        original = self.shelf_path.read_bytes()
        for content in (
            "", "author,title\nHerbert,Dune\n",
            "title,author\nNew,Writer\nMissing author\n",
            "title,author\nNew,Writer\n,Writer\n",
            'title,author\n"unterminated,Writer\n',
        ):
            with self.subTest(content=content):
                result = self.import_csv(content)
                self.assertEqual(result.returncode, 1)
                self.assertIn("shelf: error:", result.stderr)
                self.assertEqual(self.shelf_path.read_bytes(), original)

    def test_missing_file_reports_a_cli_error(self):
        result = self.shelf("import", str(self.home / "missing.csv"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("cannot read CSV file", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.shelf_path.exists())

    def test_header_only_import_does_not_create_a_shelf(self):
        result = self.import_csv("title,author\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 0 books. Skipped 0 duplicates.\n")
        self.assertFalse(self.shelf_path.exists())

    def test_help_explains_format_and_duplicate_options(self):
        result = self.shelf("import", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("title,author", result.stdout)
        self.assertIn("duplicate", result.stdout)

        self.assertIn("--non-interactive", result.stdout)
        self.assertIn("Prompt for each", result.stdout)
        self.assertIn("another copy", " ".join(result.stdout.split()))

    def test_non_interactive_skips_existing_and_csv_duplicates_and_repeat_import(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        existing = Store(self.shelf_path).load()[0].to_dict()
        content = "title,author\nDune,Frank Herbert\nNew,Writer\nNew,Writer\nDune,Other\ndune,Frank Herbert\n"
        result = self.import_csv(content, "--non-interactive")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 3 books. Skipped 2 duplicates.\n")
        books = Store(self.shelf_path).load()
        self.assertEqual(books[0].to_dict(), existing)
        self.assertEqual([b.id for b in books], [1, 2, 3, 4])
        original = self.shelf_path.read_bytes()
        result = self.import_csv(content, "--non-interactive")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 0 books. Skipped 5 duplicates.\n")
        self.assertEqual(self.shelf_path.read_bytes(), original)

    def test_duplicate_without_terminal_reports_flag_and_saves_nothing(self):
        self.shelf("add", "Dune", "Frank Herbert")
        original = self.shelf_path.read_bytes()
        result = self.import_csv("title,author\nNew,Writer\nDune,Frank Herbert\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("interactive terminal", result.stderr)
        self.assertIn("--non-interactive", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.shelf_path.read_bytes(), original)

    def interactive_import(self, content, decisions):
        source = self.home / "books.csv"
        source.write_text(content, encoding="utf-8")
        output, errors = io.StringIO(), io.StringIO()
        with patch("shelf.cli.Store", return_value=Store(self.shelf_path)), \
                patch("shelf.commands.import_books.sys.stdin.isatty", return_value=True), \
                patch("builtins.input", side_effect=decisions) as prompt, \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = main(["import", str(source)])
        return code, output.getvalue(), errors.getvalue(), prompt

    def test_interactive_skip_add_and_invalid_choice(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        existing = Store(self.shelf_path).load()[0].to_dict()
        code, output, errors, prompt = self.interactive_import(
            "title,author\nDune,Frank Herbert\nNew,Writer\nNew,Writer\nNew,Writer\n",
            ["invalid", "skip", "add", "s"],
        )
        self.assertEqual(code, 0, errors)
        self.assertIn("Choose 's'", output)
        self.assertIn("Imported 2 books. Skipped 2 duplicates.", output)
        self.assertEqual(prompt.call_count, 4)
        self.assertIn("[s]kip or [a]dd another copy", prompt.call_args.args[0])
        books = Store(self.shelf_path).load()
        self.assertEqual(books[0].to_dict(), existing)
        self.assertEqual([(b.id, b.title, b.status) for b in books[1:]],
                         [(2, "New", "to-read"), (3, "New", "to-read")])

    def test_interactive_can_add_existing_book(self):
        self.shelf("add", "Dune", "Frank Herbert")
        code, output, errors, _ = self.interactive_import(
            "title,author\nDune,Frank Herbert\n", ["a"])
        self.assertEqual(code, 0, errors)
        self.assertIn("Imported 1 books. Skipped 0 duplicates.", output)
        self.assertEqual([b.id for b in Store(self.shelf_path).load()], [1, 2])

    def test_interrupted_prompt_saves_nothing(self):
        self.shelf("add", "Dune", "Frank Herbert")
        original = self.shelf_path.read_bytes()
        for interruption in (EOFError, KeyboardInterrupt):
            with self.subTest(interruption=interruption):
                code, _, errors, _ = self.interactive_import(
                    "title,author\nNew,Writer\nDune,Frank Herbert\n", [interruption])
                self.assertEqual(code, 1)
                self.assertIn("no books imported", errors)
                self.assertEqual(self.shelf_path.read_bytes(), original)

    def test_entire_csv_is_validated_before_prompting(self):
        code, _, errors, prompt = self.interactive_import(
            "title,author\nNew,Writer\nNew,Writer\nInvalid\n", [])
        self.assertEqual(code, 1)
        self.assertIn("expected a non-empty title and author", errors)
        prompt.assert_not_called()
        self.assertFalse(self.shelf_path.exists())
