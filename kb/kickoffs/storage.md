# Storage — C1 → C2 → S5 kickoff

## Goal

In `../shelf-storage`, implement #12 (C1 tags), then #13 (C2 versioning), then #11
(S5 removal). Use one complete issue, one branch, and one PR at a time:
`c1-tags`, `c2-file-version`, then `s5-remove`. Never combine or phase issues.

## What I already checked

References are repository-relative, checked at application baseline `8d0c25e`;
planning references describe the accompanying planning changes.

- `kb/tracks.md:70` groups these three issues because `shelf/store.py` is shared; `kb/tracks.md:76` lists this track's exclusive files.
- `kb/decisions/D-0001-storage-change-order.md:5` dates the accepted decision 2026-12-07; line 32 requires C1 before C2, and line 43 requires post-C1 migration plus older tagless compatibility.
- `tests/test_store.py:30` pins both the bare-list envelope and the exact six fields at line 37: C1/C2 touch this same assertion.
- `shelf/models.py:30` serializes every dataclass field; `shelf/models.py:34` passes stored keys straight into `Book`; line 37 supplies the shared line used by commands.
- `shelf/store.py:42` loads a bare list; line 48 atomically saves through a temporary file; line 56 adds with max-ID-plus-one; line 65 moves books; line 73 finds or raises `BookNotFound`.
- `shelf/commands/list_books.py:13` already supports `--status`; `shelf/commands/add.py:20` rejects blank titles and line 22 rejects invalid status.
- `tests/test_cli.py:17` pins invalid-title behavior; line 37 pins invalid status; line 49 pins status filtering and unchanged bytes.
- `shelf/commands/import_books.py:60` independently allocates max-ID-plus-one and constructs `Book` directly, so a new tags field needs a safe default without import changes.
- `shelf/cli.py:34` converts `ShelfError` into the required CLI error path; `shelf/commands/__init__.py:18` auto-discovers new commands.

## Do this first: prove the premise

Read `kb/ACTIVE.md` first, then AGENTS.md, D-0001 and `kb/tracks.md`.
Verify `../shelf-storage`, clean/understood status, branch ownership, and the agreed
base using `pwd`, `git status --short`, and `git worktree list`. Read
`gh issue view 12 --comments`, `gh issue view 13 --comments`, and
`gh issue view 11 --comments`, including Coordination sections.
Set your private environment below and run baseline tests. For C1, demonstrate
that repeated `add --tag` is unsupported and confirm the six-field stored
contract in an isolated shelf; add tests that fail for missing tag behavior.
At each later issue's start, re-prove only its premise on the merged predecessor:
C2 sees a tagged bare list; removal is still absent after C2. Report existing
implementation, failing baseline, changed requirements, or missing context
before proceeding; do not re-derive the full repository analysis.

## Decisions already made, don't re-open them

C1 merges before C2 per D-0001; accepting the intermediate unversioned tags
change is deliberate. C2 then removal is the sequence in `kb/tracks.md:99`,
not an additional D-0001 rule. #5's malformed/offset-less date policy remains
unresolved, and #14 is discovery only; neither belongs to this session.

C1 stores lowercase, trimmed, first-occurrence-ordered unique tags; missing
legacy tags mean none. Untagged rendering stays identical, tagged rendering
adds parentheses after the author, and list status/tag filters intersect.
Preserve existing add validation; do not add tagging of existing books.
C2 writes `{ "version": 2, "books": [...] }`, defines `SCHEMA_VERSION` beside
Book, rejects unknown versions via `ShelfError`, preserves bytes on reads,
and migrates only on save. Pin version fields and cover both legacy tag shapes.
Removal requires `--yes`, preserves survivor IDs and fields, uses the specified
messages/streams/exit codes, and accepts max-ID reuse; no counter or undo.

## Scope and "report, don't fix"

Track-owned files, allocated by issue:

- C1: `shelf/models.py`, `shelf/store.py`, `shelf/commands/add.py`, `shelf/commands/list_books.py`, `tests/test_store.py`, `tests/test_cli.py`.
- C2: `shelf/models.py`, `shelf/store.py`, `tests/test_store.py`, new `tests/fixtures/shelf-v1-with-tags.json` and `tests/fixtures/shelf-v1-without-tags.json`.
- Removal: `shelf/store.py`, new `shelf/commands/remove.py`, new `tests/test_remove.py`.

Use existing test helpers without editing them. Report defects in search,
export, import, stats, hooks, packaging, README or shared planning files; do not
fix them or expand ownership silently. Preserve permissive existing date/status
loading behavior rather than deciding #5 through version validation.

## Repo rules that will fail the build

`AGENTS.md:27` requires standard library only, command modules under
`shelf/commands/`, and temporary SHELF_PATH in tests. `AGENTS.md:33` requires
passing full unittest and Stop gate plus regression coverage that fails when
new behavior is reverted. Keep older regression coverage while replacing the
obsolete bare-list save assertion in C2. `tests/support.py:18` supplies temporary
data and line 30 isolates subprocess HOME/SHELF_PATH. `.codex/hooks.json:8`
invokes the gate; `scripts/stop_gate.py:24` runs tests in this worktree.
Do not disable hooks, weaken unrelated tests, or declare completion on failures.

## Environment notes

Use Python 3.10+ (`pyproject.toml:10`) and `python3 -m shelf` from `../shelf-storage`;
no runtime dependencies, server or port are needed. Before manual mutations:

```sh
export SHELF_PATH="$(mktemp -d -t shelf-storage.XXXXXX)/books.json"
```

This is this session's private shelf across its successive branches; tests
still use fresh temporary files and fixtures should never be mutated in place.
Without an override, `shelf/store.py:27` may select real checkout/home data.
Run these per issue, from the worktree root, using a unique gate counter
(`scripts/stop_gate.py:27`):

```sh
python3 -m unittest
echo '{"session_id":"shelf-storage"}' | python3 scripts/stop_gate.py
```

Worktrees/branches share Git metadata; change branches only in your own
worktree. Use normal environment approvals for access failures; do not work in
another session's checkout. The coordinator must provide the planning documents
in this worktree before launch; report missing context instead of recreating it.

## Coordination with the other two tracks

Search in `../shelf-s2-search` owns only search command/tests; export in `../shelf-s4-export`
owns only export command/tests. All C1, C2, and S5 storage changes remain
yours. No required cross-track merge order exists; preserve Store interfaces and shared rendering so their
commands inherit changes. Report tag rendering and schema availability with
each PR; other sessions update their own tests, never yours.

Finish #12, push `c1-tags`, and open one PR closing #12. Report it and wait for
the coordinator to merge it; do not begin C2 on an unmerged/stale base or
self-merge without separate authorization. After verifying that merge, advance
this clean worktree to the updated agreed default-branch base and create
`c2-file-version`; implement all #13, open its PR, and repeat the merge wait.
Only then create `s5-remove` from the updated base for all #11. Retain three
independent PR diffs, without predecessor commits leaking into later PRs.
Re-run the full suite after relevant parallel merges; fix only owned files.

## If you find yourself making design decisions, stop and report

Stop the affected issue when it needs an unchosen public policy (for example
empty-tag acceptance, tag-filter no-match wording not fixed by the issue,
or handling corrupt envelopes beyond its criteria), a changed schema contract,
an ownership expansion, or a different merge sequence. Report evidence, impact,
and the smallest explicit decision needed. Ordinary implementation choices
within the accepted contracts may proceed. Never resolve date policy implicitly.

## Done when

For each issue, every acceptance criterion is covered and the relevant tests
fail with its implementation reverted, `python -m unittest` and the Stop gate pass, `git diff --check`
passes, the diff stays within that issue's file allocation, and exactly one PR
on its named branch closes that issue. C1 preserves prior validation/filtering;
C2 migrates tagged/tagless fixtures without read writes or tag loss; removal
preserves bytes without confirmation/for missing IDs and preserves survivors.
Session completion means three separately reviewed PRs delivered in order;
waiting for a prerequisite merge is a reported coordination state, not permission
to phase an issue or skip acceptance criteria. Merging is coordinator-owned.

## Report back

After each issue, give worktree, issue/branch/base SHA, private SHELF_PATH,
commit SHA and PR URL, changed files, premise evidence, tests/gate results,
regression evidence, and integration checks. State the exact prerequisite merge
needed before the next issue and any decisions/blockers or out-of-scope findings.
At the end, list the three PRs and their merge status separately.
