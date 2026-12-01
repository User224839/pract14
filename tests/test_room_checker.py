import unittest

from room_checker import BOOKINGS, check_availability


class TestRoomAvailability(unittest.TestCase):
    def test_valid_120_minute_booking_is_available(self):
        available, message = check_availability("R101", 300, 120)
        self.assertTrue(available)
        self.assertIn("available", message.lower())

    def test_zero_start_minute_rejected(self):
        available, message = check_availability("R101", 0, 60)
        self.assertFalse(available)
        self.assertEqual(message, "Invalid start time. Start time must be after minute 0.")

    def test_negative_start_minute_rejected(self):
        available, message = check_availability("R101", -10, 60)
        self.assertFalse(available)
        self.assertIn("Invalid start time", message)

    def test_zero_duration_rejected(self):
        available, message = check_availability("R101", 300, 0)
        self.assertFalse(available)
        self.assertEqual(message, "Invalid duration.")

    def test_duration_over_120_rejected_with_generic_message(self):
        available, message = check_availability("R101", 300, 121)
        self.assertFalse(available)
        self.assertEqual(message, "Invalid duration.")

    def test_overlapping_booking_rejected(self):
        available, message = check_availability("R101", 90, 60)
        self.assertFalse(available)
        self.assertIn("already booked", message)

    def test_adjacent_booking_accepted(self):
        # Existing R101 booking ends at minute 120; starting at 120 is adjacent.
        available, message = check_availability("R101", 120, 60)
        self.assertTrue(available)
        self.assertIn("available", message.lower())

    def test_blocked_room_rejected(self):
        available, message = check_availability("R102", 300, 60)
        self.assertFalse(available)
        self.assertIn("blocked", message.lower())

    def test_bookings_list_is_never_mutated(self):
        snapshot = [dict(b) for b in BOOKINGS]
        check_availability("R101", 90, 60)   # conflict
        check_availability("R205", 200, 30)  # conflict
        check_availability("R101", 400, 60)  # success
        self.assertEqual(snapshot, [dict(b) for b in BOOKINGS])
        self.assertEqual(len(BOOKINGS), 2)


if __name__ == "__main__":
    unittest.main()
