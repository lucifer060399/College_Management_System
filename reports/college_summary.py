"""Generate a high-level summary of college master and activity data."""

from pathlib import Path
import pandas as pd
from database.db_connection import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE_DIR / "exports"


def generate_college_summary():
    """Return overall counts and course-wise enrollment/subject summary."""
    connection = get_connection()
    try:
        counts = {}
        for table in ("courses", "students", "subjects", "attendance", "examinations", "marks"):
            counts[table] = pd.read_sql_query(f"SELECT COUNT(*) AS total FROM {table}", connection).iloc[0]["total"]

        course_summary = pd.read_sql_query("""
            SELECT c.course_id, c.course_name, c.duration,
                   COUNT(DISTINCT s.student_id) AS total_students,
                   COUNT(DISTINCT sub.subject_id) AS total_subjects
            FROM courses c
            LEFT JOIN students s ON s.course_id = c.course_id
            LEFT JOIN subjects sub ON sub.course_id = c.course_id
            GROUP BY c.course_id, c.course_name, c.duration
            ORDER BY c.course_name
        """, connection)
    finally:
        connection.close()

    overall = pd.DataFrame([{"metric": key.replace("_", " ").title(), "total": value} for key, value in counts.items()])
    EXPORT_DIR.mkdir(exist_ok=True)
    overall.to_csv(EXPORT_DIR / "college_overall_summary.csv", index=False)
    course_summary.to_csv(EXPORT_DIR / "college_course_summary.csv", index=False)
    return overall, course_summary


if __name__ == "__main__":
    overall, courses = generate_college_summary()
    print("COLLEGE OVERALL SUMMARY")
    print(overall.to_string(index=False))
    print("\nCOURSE-WISE SUMMARY")
    print(courses.to_string(index=False))
    print("\nCSV reports saved in:", EXPORT_DIR)
