# S4 — Export kickoff

## Goal

Implement all of [#10, S4: Export](https://github.com/luisgabrielm/my-shelf/issues/10)
in `../shelf-s4-export`, branch `s4-export`, one complete PR closing #10.
The other tracks are Storage — C1 → C2 → S5 in `../shelf-storage` and
S2 — Search in `../shelf-s2-search`.

## What I already checked

References are repository-relative, checked at application baseline `8d0c25e`;
planning references describe the accompanying planning changes.

- `kb/tracks.md:50` assigns #10 to export; `kb/tracks.md:54` assigns just the new export command and its test file.
- `shelf/commands/__init__.py:18` auto-discovers command modules: add `register` and a handler, without editing shared registration.
- `shelf/cli.py:31` parses and dispatches to the command with a Store; line 34 reports `ShelfError` on stderr with exit 1.
- `shelf/store.py:42` abstracts the current bare-list reader; line 48 is the write boundary export must never call.
- `shelf/models.py:18` defines the current six book fields; line 30 serializes all dataclass fields, so deriving CSV columns from it would accidentally export future tags.
- `shelf/commands/import_books.py:38` accepts only `title,author` CSV: the new six-column export is not an import-roundtrip feature.
- `tests/support.py:18` provides isolated data; line 30 runs the CLI with temporary SHELF_PATH/HOME.
- `kb/decisions/D-0001-storage-change-order.md:32` fixes C1 before C2; line 43 requires storage migration to preserve tags and older tagless compatibility.

## Do this first: prove the premise

Read `kb/ACTIVE.md` first, then AGENTS.md, D-0001, and the export section of
`kb/tracks.md`. Verify `../shelf-s4-export` with `pwd`, `git status --short`, and
`git worktree list`; establish `s4-export` on the agreed base without bringing
unrelated changes. Read `gh issue view 10 --comments` for its exact output
criteria and any newer decisions. Set your private SHELF_PATH below, run the
baseline suite, and demonstrate `python3 -m shelf export --format csv` is
currently unsupported. If the command exists, context/ownership changed, or
baseline tests fail, report evidence first. Write failing acceptance tests in
your owned file before adding the implementation.

## Decisions already made, don't re-open them

Use Store-loaded books, sorted by ID, with explicit columns. CSV header is
`id,title,author,status,added_at,finished_at`; missing finished_at is an empty
cell. CSV parsing must recover original commas, quotes, line breaks and Unicode.
Markdown columns are `ID`, `Title`, `Author`, `Status`, with embedded `|`
escaped as `\|`. `--format` is required and accepts only `csv`/`markdown`;
invalid usage exits 2. Empty shelves print only format headers/separators.
Successful export writes data only to stdout and never changes the shelf;
required CLI errors still follow argparse/Store stderr behavior.
No tags, JSON, output-file option, or import changes. D-0001 (2026-12-07)
orders storage C1 before C2; it creates no export merge prerequisite.

## Scope and "report, don't fix"

Edit only `shelf/commands/export.py` and `tests/test_export.py` (both new).
Report storage, import, stats, rendering, other-command, packaging, or hook
problems; do not fix them. Do not change shared test helpers, README, planning
documents, model fields, or command registration. Report any need for another
file before crossing ownership. #5 date handling and #14 book-club discovery
are excluded from implementation (`kb/tracks.md:133`, `kb/tracks.md:135`).

## Repo rules that will fail the build

`AGENTS.md:27` requires standard library only, commands in `shelf/commands/`,
and temporary SHELF_PATH in tests. `AGENTS.md:33` requires passing unittest,
the Stop gate, and tests that fail with each new behavior reverted. Use the
existing helper without editing it. `.codex/hooks.json:8` invokes the Stop
gate, and `scripts/stop_gate.py:24` runs the suite in this worktree; do not
disable hooks or weaken tests to complete a PR.

## Environment notes

Python 3.10+ (`pyproject.toml:10`), empty runtime dependencies (line 11), and
`python3 -m shelf` from the worktree are sufficient; no server/port or package
installation is needed. Before manual CLI operations:

```sh
export SHELF_PATH="$(mktemp -d -t shelf-s4-export.XXXXXX)/books.json"
```

Keep this session's shelf separate from both other sessions and from real
libraries (`shelf/store.py:27`); tests still get individual temporary paths.
From the worktree root, use a unique gate session ID because the gate stores
a counter (`scripts/stop_gate.py:27`):

```sh
python3 -m unittest
echo '{"session_id":"shelf-s4-export"}' | python3 scripts/stop_gate.py
```

Use the environment approval mechanism for denied worktree/GitHub access and
report unresolved failures; do not use another track's checkout. The coordinator
must make these planning files available in your base before launch; if missing,
report rather than recreate them. Do not alter another worktree's branches.

## Coordination with the other two tracks

Search (`shelf-s2-search`) edits only search command/tests. Storage (`shelf-storage`) owns
models, store, add/list/remove and their tests, and sequences #12 → #13 → #11.
Read those interfaces but never edit those files. Your explicit export columns
must remain fixed when C1 adds tags; Store.load insulates you from C2's envelope.
No mandatory cross-track merge order exists. Integrate the latest agreed base
before PR completion and, if storage changes have landed, check tagged books,
both supported storage shapes, unsupported-version errors, and no read writes
in your own test module. Do not require unmerged storage features in tests.
Report your PR and integration findings to the coordinator; do not merge or
change other sessions' PRs/worktrees.

## If you find yourself making design decisions, stop and report

Stop the affected work if it needs a new output contract (for example, a policy
for multiline Markdown cells beyond the issue), tag export, import compatibility,
global validation, or an unowned-file edit. Report the ambiguity, observed
behavior, impact, and smallest decision needed. Routine CSV-library use and
other implementation details within the specified formats may proceed.

## Done when

All #10 criteria have tests: both formats, exact headers/columns, ID ordering,
CSV reader round trips for tricky characters, Markdown pipes, empty shelves,
required/invalid format exit 2, and unchanged shelf bytes. Relevant new tests
fail without the implementation; `python -m unittest`, the Stop gate, and
`git diff --check` pass. The diff contains only your two owned files and one
PR from `s4-export` references `Closes #10`. Leave merging to the coordinator
unless separately authorized.

## Report back

Give worktree, branch/base SHA, private SHELF_PATH, commit SHA and PR URL,
owned files changed, premise evidence, tests/gate results, regression evidence,
sample CSV/Markdown from temporary data, compatibility checks, and any remaining
blockers/design questions or out-of-scope findings without fixing them.
