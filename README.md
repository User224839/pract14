# Smart Campus Room Availability Checker

A lightweight tool that answers one question: *is this campus room free for a
booking starting at minute X for Y minutes?* It ships with a small set of
fictional rooms and bookings, a pure rules engine, a browser form, and unit
tests that lock the behavior down.

## How it works

- **Data** — three rooms: `R101` "Lecture Hall 101" (open), `R102` "Lab 102"
  (blocked), and `R205` "Seminar Room 205" (open). Two existing bookings:
  `R101` from minute 60–120 ("Software Engineering Lecture") and `R205` from
  minute 180–240 ("Algorithms Seminar").
- **Checker** — `check_availability(room_id, start_minute, duration)` returns
  `(available: bool, message: str)` and never changes the bookings list.

## Acceptance criteria

| # | Rule | Behavior |
|---|------|----------|
| AC1 | Valid start | `start_minute` must be an integer greater than 0, otherwise the booking is rejected with an "Invalid start time" message. |
| AC2 | Valid duration | `duration` must be an integer in `1..120`. Anything else is rejected; durations over 120 return the generic message `"Invalid duration."` for now (refinement planned as the next step). |
| AC3 | Overlap handling | A booking that overlaps an existing booking on the same room is rejected. Adjacent bookings (one ends exactly when the next begins) are accepted. |
| AC4 | Blocked rooms | Requests against a blocked room (`R102`) are always rejected. |
| AC5 | Immutability | The checker never mutates the bookings list, on success or on failure. |

## Setup

No third-party dependencies — Python 3's standard library only.

```bash
python3 --version        # 3.8+ recommended
```

## Run the web UI

```bash
python3 room_checker.py
```

Then open <http://127.0.0.1:8000>, pick a room, enter a start minute and a
duration, and the form shows the boolean availability and the message.

## Test command

```bash
python3 -m unittest discover -s tests -v
```
