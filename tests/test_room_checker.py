"""Unit tests for the Smart Campus Room Availability Checker.

Covers AC1 (start time), AC2 (duration), AC3 (overlap) and AC4 (blocked
rooms), plus a regression test for issue #1 (duration = 121 minutes).
"""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from room_checker import BOOKINGS, check_availability  # noqa: E402


class _BookingsUnchangedMixin:
    """Snapshot the shared BOOKINGS list around every test."""

    def setUp(self):
        self._bookings_snapshot = copy.deepcopy(BOOKINGS)

    def tearDown(self):
        self.assertEqual(
            BOOKINGS, self._bookings_snapshot,
            "check_availability must never mutate the shared BOOKINGS list",
        )


# ------------------------------------------------------------------ AC2: duration

class TestDurationBoundaries(_BookingsUnchangedMixin, unittest.TestCase):
    def test_duration_120_is_valid_boundary(self):
        available, message = check_availability("R101", 300, 120)
        self.assertIs(available, True)
        self.assertEqual(
            message, "Room R101 (Lecture Hall 101) is available from minute 300 to 420."
        )

    def test_duration_1_is_valid_lower_boundary(self):
        available, _ = check_availability("R101", 300, 1)
        self.assertIs(available, True)

    def test_duration_zero_rejected_with_clear_error(self):
        available, message = check_availability("R101", 300, 0)
        self.assertIs(available, False)
        self.assertEqual(message, "Invalid duration.")

    def test_negative_duration_rejected(self):
        available, message = check_availability("R101", 300, -15)
        self.assertIs(available, False)
        self.assertEqual(message, "Invalid duration.")


class TestDuration121Regression(unittest.TestCase):
    """Regression for issue #1: 121 min must be rejected with explicit feedback."""

    def test_duration_121_rejected_with_excess_minute_feedback(self):
        bookings = copy.deepcopy(BOOKINGS)
        before = copy.deepcopy(bookings)
        global_before = copy.deepcopy(BOOKINGS)

        available, message = check_availability("R101", 300, 121, bookings)

        self.assertIs(available, False)
        self.assertIn("121 min", message)
        self.assertIn("cannot exceed 120 minutes", message)
        self.assertIn("1 minute(s)", message)
        # Existing bookings are not mutated (neither the passed list nor the global).
        self.assertEqual(bookings, before)
        self.assertEqual(len(bookings), 2)
        self.assertEqual(BOOKINGS, global_before)

    def test_duration_121_full_message(self):
        _, message = check_availability("R101", 300, 121)
        self.assertEqual(
            message,
            "Invalid duration (121 min): bookings cannot exceed 120 minutes. "
            "Please reduce duration by 1 minute(s).",
        )


# ------------------------------------------------------------------ AC3: overlap

class TestOverlap(_BookingsUnchangedMixin, unittest.TestCase):
    # Existing booking: R101 from minute 60 to 120.

    def test_overlapping_booking_rejected(self):
        available, message = check_availability("R101", 90, 60)
        self.assertIs(available, False)
        self.assertIn("already booked", message)

    def test_window_enclosing_existing_booking_rejected(self):
        available, message = check_availability("R101", 30, 120)
        self.assertIs(available, False)
        self.assertIn("already booked", message)

    def test_adjacent_after_existing_booking_accepted(self):
        # Existing booking ends at 120; new one starts exactly at 120.
        available, message = check_availability("R101", 120, 60)
        self.assertIs(available, True)
        self.assertIn("available", message)

    def test_adjacent_before_existing_booking_accepted(self):
        # New booking 30-60 ends exactly where the existing one starts.
        available, message = check_availability("R101", 30, 30)
        self.assertIs(available, True)
        self.assertIn("available", message)

    def test_overlap_check_does_not_mutate_passed_bookings(self):
        bookings = copy.deepcopy(BOOKINGS)
        before = copy.deepcopy(bookings)
        check_availability("R101", 90, 60, bookings)   # conflict
        check_availability("R101", 400, 60, bookings)  # success
        self.assertEqual(bookings, before)


# ------------------------------------------------------------------ AC4: blocked rooms

class TestBlockedRoom(_BookingsUnchangedMixin, unittest.TestCase):
    def test_blocked_room_rejected(self):
        available, message = check_availability("R102", 300, 60)
        self.assertIs(available, False)
        self.assertEqual(message, "Room R102 (Lab 102) is blocked.")


# ------------------------------------------------------------------ AC1: start time

class TestStartTime(_BookingsUnchangedMixin, unittest.TestCase):
    def test_zero_start_minute_rejected(self):
        available, message = check_availability("R101", 0, 60)
        self.assertIs(available, False)
        self.assertEqual(message, "Invalid start time. Start time must be after minute 0.")

    def test_past_negative_start_minute_rejected(self):
        available, message = check_availability("R101", -10, 60)
        self.assertIs(available, False)
        self.assertEqual(message, "Invalid start time. Start time must be after minute 0.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
