"""Generate examination-wise result details and student summaries."""

from pathlib import Path
import pandas as pd
from database.db_connection import get_connection
from modules.examination import calculate_grade

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE_DIR / "exports"


def generate_examination_report():
    """Return detailed marks and student summary DataFrames; export CSVs."""
    connection = get_connection()
    try:
        details = pd.read_sql_query("""
            SELECT st.student_id, st.name AS student_name, c.course_name,
                   sub.subject_name, e.exam_name, m.marks_obtained, e.max_marks
            FROM marks m
            JOIN students st ON st.student_id = m.student_id
            JOIN examinations e ON e.exam_id = m.exam_id
            JOIN subjects sub ON sub.subject_id = e.subject_id
            JOIN courses c ON c.course_id = st.course_id
            ORDER BY st.name, sub.subject_name, e.exam_name
        """, connection)
        students = pd.read_sql_query("""
            SELECT student_id, name AS student_name, course_id
            FROM students ORDER BY name
        """, connection)
    finally:
        connection.close()

    if not details.empty:
        details["percentage"] = (details["marks_obtained"] / details["max_marks"] * 100).round(2)
        details["grade"] = details["percentage"].apply(calculate_grade)
        details["result"] = details["percentage"].apply(lambda value: "Pass" if value >= 50 else "Fail")
        summary = details.groupby(["student_id", "student_name", "course_name"], as_index=False).agg(
            exams_attempted=("exam_name", "count"),
            average_percentage=("percentage", "mean"),
            highest_percentage=("percentage", "max"),
            lowest_percentage=("percentage", "min"),
        )
        summary["average_percentage"] = summary["average_percentage"].round(2)
        summary["overall_grade"] = summary["average_percentage"].apply(calculate_grade)
    else:
        details["percentage"] = pd.Series(dtype="float64")
        details["grade"] = pd.Series(dtype="object")
        details["result"] = pd.Series(dtype="object")
        summary = pd.DataFrame(columns=["student_id", "student_name", "course_name", "exams_attempted", "average_percentage", "highest_percentage", "lowest_percentage", "overall_grade"])

    EXPORT_DIR.mkdir(exist_ok=True)
    details.to_csv(EXPORT_DIR / "examination_details_report.csv", index=False)
    summary.to_csv(EXPORT_DIR / "examination_student_summary.csv", index=False)
    return details, summary


if __name__ == "__main__":
    details, summary = generate_examination_report()
    print("EXAMINATION DETAILS")
    print(details.to_string(index=False))
    print("\nSTUDENT EXAMINATION SUMMARY")
    print(summary.to_string(index=False))
    print("\nCSV reports saved in:", EXPORT_DIR)
