"""Integration tests for existing database modules using a temporary DB.

The real college_management.db file is never modified by these tests.
"""

import contextlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules import student as student_module
from modules import course as course_module
from modules import attendance as attendance_module
from modules import examination as examination_module

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


class DatabaseModuleTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_college.db"
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        connection.execute("INSERT INTO courses (course_name, duration) VALUES ('BCA', 3)")
        connection.execute("INSERT INTO courses (course_name, duration) VALUES ('BCom', 3)")
        connection.execute("INSERT INTO students (name, age, email, course_id) VALUES ('Rahul Sharma', 20, 'rahul@example.com', 1)")
        connection.execute("INSERT INTO students (name, age, email, course_id) VALUES ('Sneha Rao', 20, 'sneha@example.com', 2)")
        connection.execute("INSERT INTO subjects (subject_name, course_id) VALUES ('Python Programming', 1)")
        connection.execute("INSERT INTO subjects (subject_name, course_id) VALUES ('Accounts', 2)")
        connection.execute("INSERT INTO examinations (subject_id, exam_name, max_marks) VALUES (1, 'Internal 1', 50)")
        connection.commit()
        connection.close()

        self.patches = [
            patch.object(student_module, "get_connection", self.get_connection),
            patch.object(course_module, "get_connection", self.get_connection),
            patch.object(attendance_module, "get_connection", self.get_connection),
            patch.object(examination_module, "get_connection", self.get_connection),
        ]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temp_dir.cleanup()

    def get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def scalar(self, query):
        connection = self.get_connection()
        try:
            return connection.execute(query).fetchone()[0]
        finally:
            connection.close()

    def quiet_call(self, function, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            function(*args)

    def test_add_student(self):
        self.quiet_call(student_module.add_student, "Amit Kumar", 21, "amit@example.com", 1)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM students"), 3)

    def test_duplicate_student_email_is_rejected_by_database(self):
        self.quiet_call(student_module.add_student, "Another Rahul", 21, "rahul@example.com", 1)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM students"), 2)

    def test_add_course(self):
        self.quiet_call(course_module.add_course, "MCA", 2)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM courses WHERE course_name='MCA'"), 1)

    def test_attendance_validates_date(self):
        self.assertTrue(attendance_module.validate_date("2026-11-27"))
        self.assertFalse(attendance_module.validate_date("27-11-2026"))

    def test_mark_attendance(self):
        self.quiet_call(attendance_module.mark_attendance, 1, 1, "2026-11-27", "present")
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM attendance"), 1)
        self.assertEqual(self.scalar("SELECT status FROM attendance"), "Present")

    def test_duplicate_attendance_is_rejected(self):
        self.quiet_call(attendance_module.mark_attendance, 1, 1, "2026-11-27", "Present")
        self.quiet_call(attendance_module.mark_attendance, 1, 1, "2026-11-27", "Present")
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM attendance"), 1)

    def test_marks_within_maximum(self):
        self.quiet_call(examination_module.add_marks, 1, 1, 45)
        self.assertEqual(self.scalar("SELECT marks_obtained FROM marks"), 45)

    def test_marks_above_maximum_are_rejected(self):
        self.quiet_call(examination_module.add_marks, 1, 1, 55)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM marks"), 0)

    def test_student_cannot_take_another_course_exam(self):
        self.quiet_call(examination_module.add_marks, 2, 1, 40)
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM marks"), 0)

    def test_grade_calculation(self):
        self.assertEqual(examination_module.calculate_grade(95), "A+")
        self.assertEqual(examination_module.calculate_grade(85), "A")
        self.assertEqual(examination_module.calculate_grade(45), "F")


if __name__ == "__main__":
    unittest.main()
