# Project memory

## Product intent & audience

- Lightweight Smart Campus Room Availability Checker for campus users to query whether a room can be booked for a time slot.
- Provides both a simple web UI form and a programmatic rules engine callable in Python.
- Fictional seed data only (rooms R101, R102, R205; two pre-existing bookings).

## Brand personality & voice

- Practical, academic-tool tone; UI is clean and minimal with plain-language availability messages.
- Green for available, red for rejected.

## Visual design & UX direction

- Single-page form built into `room_checker.py` via a stdlib HTTP server; no external frontend dependencies.
- Form inputs: room ID, start minute, duration. Output: boolean availability + human-readable message.
- Green/red color cues for result status.

## Decisions, constraints & rationale

- Implemented in Python 3.11 using only the standard library (no pip dependencies).
- File set: `README.md`, `.gitignore`, `room_checker.py`, `tests/test_room_checker.py`.
- Time is represented as integer minutes (start_minute, duration), not datetime objects.
- Rules implemented as AC1–AC6:
  - AC1: start_minute > 0.
  - AC2: duration > 0 and <= 120; duration > 120 returns message with dynamic excess feedback.
  - AC3: reject overlapping bookings on same room; adjacent bookings (end == next start) allowed.
  - AC4: reject blocked rooms.
  - AC5: never mutate the bookings list (enforced/tested).
  - AC6: duration-message refinement now implemented — over-120 returns `"Invalid duration (N min): bookings cannot exceed 120 minutes. Please reduce duration by X minute(s)."` where X = N − 120; 0 or negative duration still returns `"Invalid duration."`.
- Blocked rooms: R102 ("Lab 102") is blocked in seed data.
- Booking approval decisions, fictional rooms, and existing booking records are frozen — do not modify.
- Testing: 9 baseline unit tests using `unittest`; 8 currently pass. One test (`test_duration_over_120_rejected_with_generic_message`) fails because it still asserts the old generic message; test file intentionally not edited per user constraint.

## Open questions & assumptions

- One failing test expects the previous generic over-120 message; user has not yet authorized editing the test file. Awaiting decision on whether to update that test to assert the new AC6 message.
- Web UI is a single-file stdlib server; no routing framework or persistent storage assumed.
- All data is in-memory and resets on restart; no database or persistence layer.