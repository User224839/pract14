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

- Implemented in Python 3.11 using only the standard library (no pip dependencies) — chosen because Python was available and keeps setup trivial.
- File set: `README.md`, `.gitignore`, `room_checker.py`, `tests/test_room_checker.py`.
- Time is represented as integer minutes (start_minute, duration), not datetime objects.
- Rules implemented as AC1–AC5:
  - AC1: start_minute > 0.
  - AC2: duration > 0 and <= 120; duration > 120 returns generic `"Invalid duration."` (planned for refinement next step).
  - AC3: reject overlapping bookings on same room; adjacent bookings (end == next start) allowed.
  - AC4: reject blocked rooms.
  - AC5: never mutate the bookings list (enforced/tested).
  - AC6: reserved for future duration-message improvement; not yet specified.
- Blocked rooms: R102 ("Lab 102") is blocked in seed data.
- Testing: 9 baseline unit tests using `unittest`; all passing. Covers valid 120-min booking, zero/negative start, zero/over-120 duration, overlap, adjacency, blocked room, and bookings immutability.

## Open questions & assumptions

- AC6 remains undefined by the user; currently documented as reserved for duration-message refinement.
- Web UI is a single-file stdlib server; no routing framework or persistent storage assumed.
- All data is in-memory and resets on restart; no database or persistence layer.