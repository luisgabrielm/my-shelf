# Current objective

Make shelf suitable for book clubs and stable for production use.

## Next step

Decide and document the policy for malformed and timezone-less `finished_at`
values in #5 before implementation. C1 (tag books, #12) is selected before
C2 (file-format versioning, #13); see [D-0001](decisions/D-0001-storage-change-order.md).

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| Resilient stats dates | [#5](https://github.com/luisgabrielm/my-shelf/issues/5) | None open | Open; current priority | Choose malformed-date and missing-offset policies |
| C1: Tag books | [#12](https://github.com/luisgabrielm/my-shelf/issues/12) | None open | Open; selected next | Implement C1 before C2 ([D-0001](decisions/D-0001-storage-change-order.md)) |

## Blockers

- #5 needs a policy decision for both malformed values and timestamps without offsets.
- C1 names the tagging issue; it does not resolve #5's date-policy gate.

## Links

- [Decision records](decisions/).
- [Agent contract and completion gates](../AGENTS.md).
- [Book-club discovery scope (#14)](https://github.com/luisgabrielm/my-shelf/issues/14).
- [File-format versioning (C2, #13)](https://github.com/luisgabrielm/my-shelf/issues/13).
