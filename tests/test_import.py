from shelf.store import Store
from tests.support import ShelfTestCase


class ImportCommandTest(ShelfTestCase):
    def import_csv(self, content):
        source = self.home / "books.csv"
        source.write_text(content, encoding="utf-8")
        return self.shelf("import", str(source))

    def test_imports_quoted_titles_and_unicode_preserving_existing_books(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "done")
        existing = Store(self.shelf_path).load()[0].to_dict()

        result = self.import_csv('title,author\n"I, Robot",Isaac Asimov\nFicções,Jorge Luis Borges\n')

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Imported 2 books.\n")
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
            "title,author\nNew,Writer\nDune,Frank Herbert\n",
            "title,author\nNew,Writer\nNew,Writer\n",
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
        self.assertEqual(result.stdout, "Imported 0 books.\n")
        self.assertFalse(self.shelf_path.exists())

    def test_help_explains_format_and_current_duplicate_limit(self):
        result = self.shelf("import", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("title,author", result.stdout)
        self.assertIn("duplicate", result.stdout)
