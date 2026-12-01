# Practice 13 Collaboration Evidence

## Scope

This report records evidence for the Smart Campus 121-minute validation change.
It uses fictional room and booking data only. The AI-assisted review was run in
read-only mode against the repository source and tests.

AI tool: ChatGPT Codex (GPT-5)

## Test evidence

Command:

```bash
python3 -m unittest discover -s tests -v
```

Observed result on 2026-12-01: **14 tests ran; all passed (`OK`)**.

| Scenario | Expected result | Observed result |
|---|---|---|
| Duration `0` | Rejected with `Invalid duration.` | Passed |
| Duration `120` | Accepted when the room is otherwise available | Passed |
| Duration `121` | Rejected with the limit and one excess minute in the message | Passed |
| Overlapping interval | Rejected as already booked | Passed |
| Blocked room `R102` | Rejected as blocked | Passed |
| Adjacent interval after a booking | Accepted | Passed |
| Adjacent interval before a booking | Accepted | Passed |
| Existing bookings after checks | Remain unchanged | Passed |

Evidence: duration and immutability assertions are in
`tests/test_room_checker.py:17-80`; overlap and adjacency assertions are in
`tests/test_room_checker.py:85-115`; blocked-room and start-time assertions are
in `tests/test_room_checker.py:120-138`.

## Read-only AI review log

### Security perspective

| Severity | Status | Finding and evidence |
|---|---|---|
| Informational | Confirmed | The focused validation change introduces no secret, permission, file-system, database, or network access. It performs integer validation and formats a response in `room_checker.py:65-73`. |
| Low | Unverified | The HTTP handler reads the declared request body length in `room_checker.py:214-216` without a size limit. The server binds to `127.0.0.1` in `room_checker.py:232-234`, so this is outside the focused change and was not reproduced as an exploitable risk. |
| Informational | Unsupported | A SQL-injection claim is unsupported because the project has no SQL or database layer. |

### Performance perspective

| Severity | Status | Finding and evidence |
|---|---|---|
| Informational | Confirmed | The new invalid-duration path adds one subtraction and message formatting in `room_checker.py:68-73`; no meaningful regression is expected. |
| Low | Unverified | Overlap detection scans the bookings list linearly in `room_checker.py:41-52`. This is acceptable for the fixed fictional dataset and was not benchmarked for large production data. |

### Test perspective

| Severity | Status | Finding and evidence |
|---|---|---|
| Informational | Confirmed | The 121-minute regression checks rejection, all required message fragments, the full message, and unchanged bookings in `tests/test_room_checker.py:55-80`. |
| Informational | Confirmed | Boundary, overlap, adjacency, blocked-room, and invalid-start cases are covered in `tests/test_room_checker.py:32-138`. |
| Low | Confirmed | The focused suite calls `check_availability` directly; it does not add an HTTP-level test for `Handler.do_POST` in `room_checker.py:210-226`. This is non-blocking for the validation-function change. |

Review decision: no confirmed security or performance blocker was found. The
focused change is supported by the required regression and boundary tests.
Human review and approval remain required before merge.

## Bounded background-agent task for Issue #4

Goal: add regression coverage for a 121-minute booking request without changing
booking decisions or fictional booking data.

Boundaries:

- Work on an isolated branch named `test/duration-121-regression`.
- Allowed edit: `tests/test_room_checker.py` only.
- Read-only inspection is allowed for `room_checker.py`, `README.md`, and Git
  history.
- Runtime: Python 3 standard library in an isolated local sandbox.
- Allowed commands: `git status`, `git diff`, `git log`, and
  `python3 -m unittest discover -s tests -v`.
- Do not read or create secrets, use production systems, change permissions,
  access production data, deploy, or push/merge directly to `main`.
- Use fictional test data only.

Required result:

1. A feature branch and focused diff.
2. Test output showing the 121-minute result and full regression suite.
3. A pull-request description with risks and evidence.
4. Human review and approval before merge.

Rollback: if a required check fails or review rejects the change, leave the PR
open and document the blocker. If an already merged test change must be undone,
revert its merge commit through a reviewed rollback PR and rerun the full suite.

## Evidence matrix

| Work item | Branch | Commit | Pull request | Human review | Test result |
|---|---|---|---|---|---|
| Issue #3 (`Issue #1`) validation feedback | `fix/duration-feedback` | `49b9ccc` | PR #1 | No review recorded on GitHub | Current full suite: 14/14 passed |
| Issue #4 (`Issue #2`) regression coverage | `test/duration-121-regression` | `d0954f2` | PR #2 | No review recorded on GitHub | Current full suite: 14/14 passed |
| Duration documentation and evidence | `docs/duration-limit` | `78a60fe` | PR #5 | Requested from `User224839`; pending | Current full suite: 14/14 passed |

Repository baseline: `332e649d600f7d052da63e5e07068ab12c8982db`.
Record the final `main` commit after all required reviews and merges are complete.

## Reflection

Separating implementation, regression tests, and documentation kept each diff
small and made ownership visible. The regression suite verified that the clearer
121-minute message did not change booking decisions or mutate existing bookings.
Review evidence must be recorded before the remaining PR is merged; an approval
cannot be replaced by an AI review.
