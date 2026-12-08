# S2 — Search kickoff

## Goal

Implement all of [#9, S2: Search](https://github.com/luisgabrielm/my-shelf/issues/9)
in `../shelf-s2-search`, branch `s2-search`, with one complete PR closing #9.
The parallel tracks are storage in `../shelf-storage` and export in `../shelf-s4-export`.

## What I already checked

References are repository-relative and were checked at application baseline
`8d0c25e`; planning-file references describe the accompanying planning changes.
Verify only the premises below rather than repeating issue discovery.

- `kb/tracks.md:29` assigns #9 to this track; `kb/tracks.md:33` assigns exactly two files.
- `shelf/commands/__init__.py:18` discovers command modules and calls `register`; no registration-list edit is needed.
- `shelf/cli.py:31` dispatches the handler with a `Store`; `shelf/cli.py:34` turns `ShelfError` into stderr and exit 1.
- `shelf/store.py:42` returns books in stored order and treats a missing file as empty.
- `shelf/commands/list_books.py:27` prints each `Book` directly; `shelf/models.py:37` owns the shared book-line rendering.
- `tests/support.py:18` creates isolated temporary data; `tests/support.py:30` runs the actual module CLI with temporary `SHELF_PATH` and HOME.
- `kb/tracks.md:133` excludes #5 pending date policy and `kb/tracks.md:135` excludes #14 pending discovery.

## Do this first: prove the premise

Read `kb/ACTIVE.md` before anything else, then AGENTS.md, D-0001, and the search
section of `kb/tracks.md`. Confirm you are in `../shelf-s2-search` using `pwd`,
`git status --short`, and `git worktree list`; establish `s2-search` from the
coordinator's agreed base without including unrelated local changes.
Read `gh issue view 9 --comments` and check for newer scope decisions.
Set the private environment below, run the baseline suite, and demonstrate
that `python3 -m shelf search Dune` is currently an unrecognized command.
If it already works, ownership differs, or the baseline fails, report that
evidence before implementing. Then add regression tests in your owned file
and show the relevant tests fail before adding the command.

## Decisions already made, don't re-open them

Case-insensitive substring matching covers title or author, including accented
letters; it does not remove accents or add fuzzy/regex/tag/status search.
Use `Store.load()` and shared rendering, preserving list order. No match prints
`No books match "TEXT".` with the original query and exits 0; missing TEXT
is argparse usage error 2. Search never saves or rewrites the shelf.
Tags may appear in shared rendering after C1, but are not searchable.
[D-0001](../decisions/D-0001-storage-change-order.md), accepted 2026-12-07,
requires C1 before C2; that sequence belongs to the storage session.

## Scope and "report, don't fix"

Edit only `shelf/commands/search.py` and `tests/test_search.py` (both new).
Report defects in storage, rendering, other commands, test helpers, date
policy, hooks, or packaging; do not fix them in this PR. Do not update shared
planning files, README, or another track's tests. Report a need for ownership
expansion before editing an unowned file.

## Repo rules that will fail the build

`AGENTS.md:27` requires standard library only, new commands under
`shelf/commands/`, and temporary `SHELF_PATH` in tests. `AGENTS.md:33` requires
the complete unittest suite, Stop gate, and a regression test that fails when
each new behavior is reverted. Do not weaken existing assertions.
`.codex/hooks.json:8` invokes the Stop gate, and `scripts/stop_gate.py:24`
executes the suite in the current worktree. Run both required commands from
your worktree root; tests cannot be bypassed to declare completion.

## Environment notes

Python 3.10+ is required (`pyproject.toml:10`); runtime dependencies are empty
(`pyproject.toml:11`). Use `python3 -m shelf` from the worktree; no installation,
server, or port is needed. In your session shell, before any CLI mutation:

```sh
export SHELF_PATH="$(mktemp -d -t shelf-s2-search.XXXXXX)/books.json"
```

Keep that private value for manual probes; individual tests still create
their own temporary files. Without the override, `shelf/store.py:27` can
select checkout data or the real home library. `scripts/stop_gate.py:27`
uses a session counter, so validate with a distinct session identifier:

```sh
python3 -m unittest
echo '{"session_id":"shelf-s2-search"}' | python3 scripts/stop_gate.py
```

If worktree access or GitHub network access is denied, use the environment's
approval mechanism and report unresolved access failures; do not relocate
work into another track's checkout. The coordinator must make the planning
documents available in the worktree before launch; report missing context.

## Coordination with the other two tracks

Storage (`shelf-storage`) owns models, store, add/list/remove and their tests; export
(`shelf-s4-export`) owns only export command/tests. You may read those files, not edit
them. There is no mandatory cross-track merge order. Do not copy the current
untagged format into search. Before PR completion, integrate the latest agreed
base and verify tagged rendering if C1 has landed, and legacy/versioned reads
and unsupported-version errors if C2 has landed, using your own test file.
Do not add tests that require an unmerged storage implementation.
Report your PR and compatibility observations to the coordinator; do not merge
other tracks' PRs or alter their worktrees.

## If you find yourself making design decisions, stop and report

Stop the affected work if satisfying the issue requires choosing a new public
contract, changing search semantics, changing storage, or crossing ownership.
Report the exact conflict, evidence, and a concrete question/options; routine
implementation choices within the stated contracts do not need escalation.

## Done when

All #9 criteria have regression coverage: title/author matches, case and accents,
shared rendering/order, exact no-match output, missing query exit 2, empty shelf,
and byte-for-byte no writes. Relevant new tests fail without the implementation;
`python -m unittest` and the Stop gate pass with it. `git diff --check` passes, the PR diff
contains only your two files, and one PR from `s2-search` references `Closes #9`.
Leave merging to the coordinator unless separately authorized.

## Report back

Give worktree, branch, base SHA, private SHELF_PATH, commit SHA, PR URL, owned
files changed, the initial premise/reproduction result, tests and gate results,
regression evidence, compatibility with the other tracks, and remaining blockers
or decisions. Report unexpected findings without including fixes outside scope.
