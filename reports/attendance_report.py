"""Generate student-wise and course-wise attendance reports."""

from pathlib import Path
import pandas as pd
from database.db_connection import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE_DIR / "exports"


def generate_attendance_report():
    """Return two DataFrames and export them as CSV files."""
    connection = get_connection()
    try:
        student_report = pd.read_sql_query("""
            SELECT s.student_id, s.name AS student_name, c.course_name,
                   COUNT(a.attendance_id) AS total_classes,
                   COALESCE(SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END), 0)
                       AS present_classes,
                   COALESCE(SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END), 0)
                       AS absent_classes
            FROM students s
            JOIN courses c ON c.course_id = s.course_id
            LEFT JOIN attendance a ON a.student_id = s.student_id
            GROUP BY s.student_id, s.name, c.course_name
            ORDER BY s.name
        """, connection)

        course_report = pd.read_sql_query("""
            SELECT c.course_id, c.course_name,
                   COUNT(a.attendance_id) AS total_records,
                   COALESCE(SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END), 0)
                       AS present_records,
                   COALESCE(SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END), 0)
                       AS absent_records
            FROM courses c
            LEFT JOIN students s ON s.course_id = c.course_id
            LEFT JOIN attendance a ON a.student_id = s.student_id
            GROUP BY c.course_id, c.course_name
            ORDER BY c.course_name
        """, connection)
    finally:
        connection.close()

    for frame in (student_report, course_report):
        total_col = "total_classes" if "total_classes" in frame else "total_records"
        present_col = "present_classes" if "present_classes" in frame else "present_records"
        frame["attendance_percentage"] = 0.0
        mask = frame[total_col] > 0
        frame.loc[mask, "attendance_percentage"] = (
            frame.loc[mask, present_col] / frame.loc[mask, total_col] * 100
        ).round(2)

    EXPORT_DIR.mkdir(exist_ok=True)
    student_report.to_csv(EXPORT_DIR / "attendance_student_report.csv", index=False)
    course_report.to_csv(EXPORT_DIR / "attendance_course_report.csv", index=False)
    return student_report, course_report


if __name__ == "__main__":
    students, courses = generate_attendance_report()
    print("STUDENT ATTENDANCE REPORT")
    print(students.to_string(index=False))
    print("\nCOURSE ATTENDANCE REPORT")
    print(courses.to_string(index=False))
    print("\nCSV reports saved in:", EXPORT_DIR)
