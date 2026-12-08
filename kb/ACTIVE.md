# Current objective

Make shelf suitable for book clubs and stable for production use.

## Next step

Decide and document the policy for malformed and timezone-less `finished_at`
values in #5 before implementation. C1 (tag books, #12) is selected before
C2 (file-format versioning, #13); see [D-0001](decisions/D-0001-storage-change-order.md).

## Active tracks

| Track | Issue | PR | State | Next gate |
| --- | --- | --- | --- | --- |
| S2 — Search | [#9](https://github.com/luisgabrielm/my-shelf/issues/9) | One issue, one PR; not started | Ready; priority 7.00 | Own search command/tests; no cross-track merge dependency |
| S4 — Export | [#10](https://github.com/luisgabrielm/my-shelf/issues/10) | One issue, one PR; not started | Ready; priority 4.00 | Own export command/tests; retain fixed output columns |
| Storage — C1 → C2 → S5 | [#12](https://github.com/luisgabrielm/my-shelf/issues/12), [#13](https://github.com/luisgabrielm/my-shelf/issues/13), [#11](https://github.com/luisgabrielm/my-shelf/issues/11) | Three separate issue PRs; not started | Ready; priority 2.60 | Merge #12 before #13 per [D-0001](decisions/D-0001-storage-change-order.md), then #11 |

See [tracks.md](tracks.md) for exclusive file ownership, score rationale, and
merge constraints. Scores rank available implementation work; #5 remains the
current policy priority and is not an implementation track until resolved.

## Blockers

- #5 needs a policy decision for both malformed values and timestamps without offsets.
- C1 names the tagging issue; it does not resolve #5's date-policy gate.
- #14 needs discovery, a human choice, and concrete follow-up issues before implementation; it is not an implementation track.

## Links

- [Decision records](decisions/).
- [Agent contract and completion gates](../AGENTS.md).
- [Book-club discovery scope (#14)](https://github.com/luisgabrielm/my-shelf/issues/14).
- [File-format versioning (C2, #13)](https://github.com/luisgabrielm/my-shelf/issues/13).
