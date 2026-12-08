---
id: D-0001
title: Implement C1 before C2
status: accepted
decided_on: 2026-12-07
---

## Context

Shelf is being prepared for book clubs and production use, but usage is still
low enough to accept breaking storage changes.
[C1: Tag books (#12)](https://github.com/luisgabrielm/my-shelf/issues/12)
adds stored tags; [C2: Version the shelf file format (#13)](https://github.com/luisgabrielm/my-shelf/issues/13)
introduces a versioned storage envelope and schema checks.

In [tests/test_store.py](../../tests/test_store.py),
`StoreTest.test_the_file_is_a_json_list_of_books` asserts both a bare JSON list
and the exact stored fields: `id`, `title`, `author`, `status`, `added_at`, and
`finished_at`. Both issues must change this test: C1 adds `tags` to the field
contract, while C2 changes the envelope and pins fields by schema version.
Their implementation order therefore affects the storage contract and tests.

## Options considered

- C2 before C1: establish versioning first, then introduce tags through the
  versioned contract. This was Codex's recommended order.
- C1 before C2: deliver tagging first and adapt versioning to the resulting
  storage shape, accepting an intermediate unversioned format change.

## Decision

Implement C1 before C2. We deliberately override Codex's recommendation because
Shelf is not widely used yet and breaking changes are currently affordable.
This decision orders the two storage issues; it does not resolve the separate
date-handling policy in #5.

## Consequences

- C1 updates the stored-field assertion for tags and retains its requirement
  to load older books without tags.
- The tagging change lands before file-format versioning protects that change.
  Older Shelf versions may reject records containing tags.
- C2 must build on the post-C1 book fields and cover migration of the resulting
  unversioned files, including compatibility with older books without tags.
- Both issues will touch the storage contract tests; implement them in the
  chosen order and keep regression coverage for each behavior.
