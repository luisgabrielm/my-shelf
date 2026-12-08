# Implementation tracks

Assessed on 2026-12-08 against the seven open issues and
[D-0001](decisions/D-0001-storage-change-order.md), accepted 2026-12-07.
Three tracks cover the five ready issues; #5 and #14 are excluded below.
Each track is one session in one worktree with exclusive file ownership.
Each issue is implemented completely in its own PR, without phases or a
combined track PR; the storage session advances its worktree after each merge.

## Priorities

These are planning estimates, not measured business outcomes. Business value
(BV), time criticality (TC), and risk reduction (RR) use a common 1–5 scale:
1 is low and 5 is high. Effort (E) uses relative points on the same 1–5 range,
including implementation, regression tests, and integration for the whole track;
1 is a small command and 5 is several coordinated changes.
Priority = (BV + TC + RR) / E; higher scores go first when capacity is limited.
Priority does not override merge dependencies or #5's separate policy gate.
With three sessions, all three tracks can start concurrently.

| Rank | Track | Issues (one PR each) | BV | TC | RR | E | Priority |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | S2 — Search | [#9](https://github.com/luisgabrielm/my-shelf/issues/9) | 4 | 2 | 1 | 1 | (4 + 2 + 1) / 1 = **7.00** |
| 2 | S4 — Export | [#10](https://github.com/luisgabrielm/my-shelf/issues/10) | 4 | 2 | 2 | 2 | (4 + 2 + 2) / 2 = **4.00** |
| 3 | Storage — C1 → C2 → S5 | [#12](https://github.com/luisgabrielm/my-shelf/issues/12), [#13](https://github.com/luisgabrielm/my-shelf/issues/13), [#11](https://github.com/luisgabrielm/my-shelf/issues/11) | 5 | 3 | 5 | 5 | (5 + 3 + 5) / 5 = **2.60** |

## S2 — Search track

Issue: #9 (S2), one PR.

Owned files:

- `shelf/commands/search.py` (new).
- `tests/test_search.py` (new).

Merge constraints: no required order relative to the other tracks. Use
`Store.load()` and the shared book rendering rather than parsing JSON or
copying the book-line format. Search matches title/author only; tagged books
still render like `list`, including tags after C1. Keep all search tests in
the owned test file, including compatibility checks after storage merges.
Do not edit `models.py`, `store.py`, `list_books.py`, or shared test helpers.

- **BV = 4:** Finding existing titles or authors directly removes the need to scan a growing shelf manually.
- **TC = 2:** The command has no stated deadline and users can currently inspect `list`.
- **RR = 1:** Read-only searching adds convenience with little direct reduction in storage or production risk.
- **E = 1:** One command and one test module cover matching, rendering, usage errors, and file immutability without changing shared code.

## S4 — Export track

Issue: #10 (S4), one PR.

Owned files:

- `shelf/commands/export.py` (new).
- `tests/test_export.py` (new).

Merge constraints: no required order relative to the other tracks. Read through
`Store.load()` and explicitly select the specified six CSV and four Markdown
columns; C1's tags must not become export columns through `Book.to_dict()`.
Check ID order, escaping, unsupported-version errors once C2 lands, and no
file writes in this track's own tests. Do not edit storage or shared helpers.

- **BV = 4:** CSV and Markdown let readers share their shelf in spreadsheets and book-club documents.
- **TC = 2:** Export has no stated deadline and access to the underlying JSON remains possible.
- **RR = 2:** Explicit portable output reduces dependence on manual extraction from an internal storage format.
- **E = 2:** Two output formats require separate escaping, ordering, empty-shelf, and read-only regression coverage.

## Storage — C1 → C2 → S5 track

Issues: #12 (C1), #13 (C2), and #11 (S5), three complete PRs in that order.
They belong to one track because all edit `shelf/store.py`, and C1/C2 also
share the model and exact stored-field test.

Owned files (the union for all three PRs):

- `shelf/models.py`.
- `shelf/store.py`.
- `shelf/commands/add.py`.
- `shelf/commands/list_books.py`.
- `shelf/commands/remove.py` (new).
- `tests/test_store.py`.
- `tests/test_cli.py`.
- `tests/test_remove.py` (new).
- `tests/fixtures/shelf-v1-with-tags.json` (new C2 fixture).
- `tests/fixtures/shelf-v1-without-tags.json` (new C2 fixture).

Merge constraints:

1. Merge the complete C1 PR (#12) first, as required by D-0001; update the
   stored-field assertion for tags, preserve tagless loading, and combine
   `--status` and `--tag` filters because S1 is already implemented.
2. Base C2 (#13) on merged C1. Preserve post-C1 fields and tags in version 2,
   cover migration from both tagged and older tagless bare lists, pin fields
   per schema version, keep reads byte-for-byte unchanged, and reject unknown
   versions through `ShelfError`. The shared assertion in
   `StoreTest.test_the_file_is_a_json_list_of_books` is a textual overlap;
   differing field/version assumptions are also a semantic conflict even if
   Git merges the code cleanly.
3. Merge removal (#11) after C2. This is this plan's sequencing choice, not an
   additional D-0001 requirement: it lets removal target the settled save
   format and test preservation of surviving tags, migration on confirmed
   removal, and no writes on unconfirmed or unknown-ID removals. Preserve IDs
   and the issue's accepted highest-ID reuse behavior; do not introduce a counter.

No required cross-track merge order exists if command tracks respect the
store and rendering contracts above. After each relevant merge, run the full
suite against the combined result; each track fixes its own files. New
commands are discovered automatically, so no track needs to edit
`shelf/commands/__init__.py` or `shelf/cli.py`.

- **BV = 5:** Tags support topic and book-club groups, removal corrects mistakes, and versioning supports dependable continued use.
- **TC = 3:** C1 must precede C2, so starting this dependent sequence promptly limits the delay before version protection lands despite no external deadline.
- **RR = 5:** Schema guards, legacy migration coverage, and explicit deletion confirmation address the track's main compatibility and data-loss risks.
- **E = 5:** Three separate PRs coordinate model, storage, command behavior, migration fixtures, and shared regression tests.

## Merge graph

An arrow means **merges before**, not a priority ranking. Each node is one
complete issue PR; disconnected tracks can merge independently.

```mermaid
flowchart LR
    subgraph Storage["Storage — C1 → C2 → S5"]
        C1["#12 C1: Tags"] -->|D-0001| C2["#13 C2: Versioning"]
        C2 -->|Plan sequence| Remove["#11 S5: Remove"]
    end
    Search["S2 — Search: #9"]
    Export["S4 — Export: #10"]
```

## Not ready: no implementation track

- **#5:** Agree and document both malformed-date and missing-offset policies
  before implementing the issue as a single PR; D-0001 does not resolve them.
- **#14:** Discovery questions/options and a human selection are still missing;
  this issue explicitly excludes code, and selected implementation work needs
  concrete follow-up issues before it can receive ownership or a score.

S1 and S6 are not open; their implemented list-filter and add-validation
behavior must be preserved by C1, but they need no new track or PR.

Shared project files outside the ownership lists remain unchanged by these
implementation tracks. This planning change owns `kb/tracks.md` and
`kb/ACTIVE.md`; track sessions should not concurrently update those files.
If implementation needs another shared file, revise ownership before editing.
All work stays standard-library-only, tests isolate data with temporary
`SHELF_PATH`, and each issue PR must pass `python3 -m unittest` and the Stop gate.

## Session names and kickoff prompts

Use the issue identifiers S2 and S4 for the single-issue tracks. The Storage
track spans C1, C2, and S5, so its session name describes the shared ownership
rather than borrowing a single issue identifier. Worktree suffixes and prompt
filenames match these names; branch names continue to identify individual issues.

| Track | Worktree | Kickoff | Issue branches, in order |
| --- | --- | --- | --- |
| S2 — Search | `../shelf-s2-search` | [s2-search.md](kickoffs/s2-search.md) | `s2-search` |
| S4 — Export | `../shelf-s4-export` | [s4-export.md](kickoffs/s4-export.md) | `s4-export` |
| Storage — C1 → C2 → S5 | `../shelf-storage` | [storage.md](kickoffs/storage.md) | `c1-tags` → `c2-file-version` → `s5-remove` |
