"""Unit tests for reusable validation and display helpers."""

import unittest
from utils.input_validation import (
    is_valid_name, is_valid_email, is_valid_age,
    is_valid_date, normalize_attendance_status,
)
from utils.helpers import format_percentage


class TestInputValidation(unittest.TestCase):
    def test_valid_and_invalid_names(self):
        self.assertTrue(is_valid_name("Rahul Sharma"))
        self.assertTrue(is_valid_name("Anne-Marie O'Neil"))
        self.assertFalse(is_valid_name(""))
        self.assertFalse(is_valid_name("Rahul123"))

    def test_email_validation(self):
        self.assertTrue(is_valid_email("rahul@example.com"))
        self.assertFalse(is_valid_email("rahul.example.com"))

    def test_age_validation(self):
        self.assertTrue(is_valid_age(20))
        self.assertFalse(is_valid_age(0))
        self.assertFalse(is_valid_age(20.5))
        self.assertFalse(is_valid_age(True))

    def test_date_validation(self):
        self.assertTrue(is_valid_date("2026-11-27"))
        self.assertFalse(is_valid_date("27-11-2026"))
        self.assertFalse(is_valid_date("2026-02-30"))

    def test_attendance_status_normalization(self):
        self.assertEqual(normalize_attendance_status(" present "), "Present")
        self.assertEqual(normalize_attendance_status("ABSENT"), "Absent")
        self.assertIsNone(normalize_attendance_status("Late"))

    def test_percentage_formatting(self):
        self.assertEqual(format_percentage(87), "87.00%")


if __name__ == "__main__":
    unittest.main()
