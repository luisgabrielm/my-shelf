Read [kb/ACTIVE.md](kb/ACTIVE.md) before anything else; consult
[kb/decisions/](kb/decisions/) for recorded choices and rationale.

# Agent contract for shelf

## Map

- `kb/`: active work and decision records.
- `shelf/`: application code.
- `shelf/commands/`: command implementations.
- `tests/`: automated checks and shared test helpers.
- `issues/`: issue implementation plans.
- `scripts/`: development gates.
- `.codex/`: agent hook configuration.
- `README.md`: user-facing setup and usage.

## Commands

Run from the repository root:

- Tool: `python3 -m shelf --help`
- Tests: `python3 -m unittest`
- Stop gate: `echo '{}' | python3 scripts/stop_gate.py`

## Change rules

- Use the Python standard library only.
- Put new commands in `shelf/commands/`.
- Tests must use a temporary `SHELF_PATH`.

## Done

- `python3 -m unittest` passes.
- The Stop gate passes.
- Each new behavior has a test that fails when its implementation is reverted.
