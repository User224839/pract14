"""Smart Campus Room Availability Checker.

Core rules engine plus a tiny standard-library web UI so the same
checker powers both the command line and the browser form.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------- data

ROOMS = [
    {"id": "R101", "name": "Lecture Hall 101", "blocked": False},
    {"id": "R102", "name": "Lab 102", "blocked": True},
    {"id": "R205", "name": "Seminar Room 205", "blocked": False},
]

BOOKINGS = [
    {"room_id": "R101", "start_minute": 60, "end_minute": 120,
     "title": "Software Engineering Lecture"},
    {"room_id": "R205", "start_minute": 180, "end_minute": 240,
     "title": "Algorithms Seminar"},
]

MAX_DURATION = 120

# ---------------------------------------------------------------- checker

INVALID_START = "Invalid start time. Start time must be after minute 0."
INVALID_DURATION = "Invalid duration."
ROOM_NOT_FOUND = "Unknown room."


def find_room(room_id):
    for room in ROOMS:
        if room["id"] == room_id:
            return room
    return None


def is_overlapping(room_id, start_minute, end_minute, bookings):
    """AC3: any existing booking on this room that overlaps the window.

    Touching (adjacent) bookings are allowed: a booking ending at
    minute 120 does not conflict with one starting at minute 120.
    """
    for booking in bookings:
        if booking["room_id"] != room_id:
            continue
        if start_minute < booking["end_minute"] and booking["start_minute"] < end_minute:
            return True
    return False


def check_availability(room_id, start_minute, duration, bookings=BOOKINGS):
    """Return (available: bool, message: str). Never mutates `bookings`."""
    room = find_room(room_id)
    if room is None:
        return False, ROOM_NOT_FOUND

    # AC1
    if not isinstance(start_minute, int) or start_minute <= 0:
        return False, INVALID_START

    # AC2
    if not isinstance(duration, int) or duration <= 0:
        return False, INVALID_DURATION
    if duration > MAX_DURATION:
        excess = duration - MAX_DURATION
        return False, (
            f"Invalid duration ({duration} min): bookings cannot exceed "
            f"{MAX_DURATION} minutes. Please reduce duration by {excess} minute(s)."
        )

    # AC4
    if room["blocked"]:
        return False, f"Room {room['id']} ({room['name']}) is blocked."

    end_minute = start_minute + duration

    # AC3
    if is_overlapping(room_id, start_minute, end_minute, bookings):
        return False, (
            f"Room {room['id']} ({room['name']}) is already booked "
            f"between minutes {start_minute} and {end_minute}."
        )

    return True, (
        f"Room {room['id']} ({room['name']}) is available "
        f"from minute {start_minute} to {end_minute}."
    )

# ---------------------------------------------------------------- web UI

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Campus Room Availability</title>
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: flex; align-items: center;
    justify-content: center; padding: 24px;
    font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
    background: #f4f6f8; color: #1c2733; line-height: 1.5;
  }
  .card {
    width: 100%; max-width: 420px; background: #fff; border-radius: 12px;
    padding: 32px; box-shadow: 0 4px 20px rgba(28, 39, 51, .08);
  }
  h1 { font-size: 1.35rem; margin: 0 0 4px; letter-spacing: -.01em; }
  p.sub { margin: 0 0 24px; color: #5b6b7b; font-size: .9rem; }
  label { display: block; font-size: .8rem; font-weight: 600; margin: 14px 0 6px; }
  select, input {
    width: 100%; padding: 10px 12px; border: 1px solid #c9d3dd;
    border-radius: 8px; font: inherit; background: #fff;
  }
  select:focus, input:focus { outline: 2px solid #1668a8; outline-offset: 1px; border-color: #1668a8; }
  button {
    margin-top: 20px; width: 100%; padding: 12px; border: 0; border-radius: 8px;
    background: #1668a8; color: #fff; font: inherit; font-weight: 600; cursor: pointer;
    transition: background .15s ease;
  }
  button:hover { background: #0f4f83; }
  button:disabled { background: #7fa8c6; cursor: wait; }
  .result { margin-top: 20px; padding: 14px 16px; border-radius: 8px; display: none; }
  .result.show { display: block; }
  .result .verdict { font-weight: 700; }
  .result.available { background: #e6f4ea; border: 1px solid #9fd4ae; color: #14532d; }
  .result.unavailable { background: #fdecea; border: 1px solid #f0a8a0; color: #7f1d1d; }
</style>
</head>
<body>
<main class="card">
  <h1>Campus Room Availability</h1>
  <p class="sub">Check whether a room is free for a booking window.</p>
  <form id="check-form">
    <label for="room">Room</label>
    <select id="room" required>
      <option value="R101">R101 - Lecture Hall 101</option>
      <option value="R102">R102 - Lab 102</option>
      <option value="R205">R205 - Seminar Room 205</option>
    </select>
    <label for="start">Start minute (0-1439)</label>
    <input id="start" type="number" min="1" step="1" placeholder="e.g. 30" required>
    <label for="duration">Duration in minutes (1-120)</label>
    <input id="duration" type="number" min="1" max="120" step="1" placeholder="e.g. 60" required>
    <button type="submit">Check availability</button>
  </form>
  <div id="result" class="result" role="status" aria-live="polite">
    <div class="verdict" id="verdict"></div>
    <div id="message"></div>
  </div>
</main>
<script>
const form = document.getElementById('check-form');
const result = document.getElementById('result');
const verdict = document.getElementById('verdict');
const message = document.getElementById('message');
const submit = form.querySelector('button');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const payload = {
    room_id: document.getElementById('room').value,
    start_minute: Number(document.getElementById('start').value),
    duration: Number(document.getElementById('duration').value),
  };
  submit.disabled = true;
  try {
    const response = await fetch('/api/check', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    verdict.textContent = data.available ? 'Available: true' : 'Available: false';
    message.textContent = data.message;
    result.classList.remove('available', 'unavailable');
    result.classList.add(data.available ? 'available' : 'unavailable', 'show');
  } catch (error) {
    verdict.textContent = 'Available: false';
    message.textContent = 'Could not reach the checker. Please try again.';
    result.classList.remove('available');
    result.classList.add('unavailable', 'show');
  } finally {
    submit.disabled = false;
  }
});
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, content_type, body):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        self._send(200, "text/html; charset=utf-8", PAGE)

    def do_POST(self):
        if self.path != "/api/check":
            self._send(404, "application/json", '{"error": "Not found"}')
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            available, message = check_availability(
                data.get("room_id"),
                data.get("start_minute"),
                data.get("duration"),
            )
            body = json.dumps({"available": available, "message": message})
            self._send(200, "application/json", body)
        except (ValueError, json.JSONDecodeError):
            self._send(400, "application/json",
                       '{"available": false, "message": "Invalid request."}')

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Room availability checker running at http://127.0.0.1:8000")
    server.serve_forever()
