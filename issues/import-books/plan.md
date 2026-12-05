# CSV book import plan

Command: `python3 -m shelf import FILE`

## 1. Import new books from CSV — complete

- [x] Register the `import FILE` command and explain the CSV format in CLI help.
- [x] Read a UTF-8 CSV with the header `title,author`, handling quoted titles such as `"I, Robot"`.
- [x] Import new books with increasing IDs and the default `to-read` status, preserving existing books and their reading progress.
- [x] Validate the complete input before saving; report invalid headers, rows, and unreadable files as CLI errors.
- [x] Test the command and commit the implementation.

Completed in commit `0f803b8` (`Add CSV import command for new books`). All 22 tests passed.

Task 2 replaces the initial duplicate-error behavior with prompts or automatic skipping.

## 2. Handle exact duplicates — complete

- [x] Identify duplicates by the exact title-and-author pair, including books added earlier in the same import.
- [x] Prompt for each duplicate by default, offering **skip** or **add another copy**.
- [x] Add `--non-interactive` to automatically skip exact duplicates and continue importing new books.
- [x] Preserve existing books and their reading progress when skipping duplicates.
- [x] Report imported and skipped counts.
- [x] Explain the default prompt behavior and `--non-interactive` in CLI messages and help, including `python3 -m shelf import --help`.
- [x] If a duplicate requires prompting but no interactive terminal is available, fail with a clear message suggesting `--non-interactive`.
- [x] Test interactive decisions, automatic skipping, duplicates within one CSV, repeat imports, and the help/error messages.

Example unattended usage:

```sh
python3 -m shelf import books.csv --non-interactive
```

The chosen name is `--non-interactive`: it describes a CLI that runs without prompting. The default prompts allow intentional extra copies; automatic skipping makes unattended and repeated imports convenient.

Implemented with full CSV validation before prompting and no writes on cancelled
prompts. All 28 tests passed, covering interactive decisions, automatic skipping,
repeat imports, preserved progress, and CLI help/errors.
