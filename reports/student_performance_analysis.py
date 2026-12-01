
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from database.db_connection import get_connection


# ==========================================================
# 1. PROJECT CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = BASE_DIR / "exports"

EXPORT_DIR.mkdir(exist_ok=True)


# ==========================================================
# 2. DATABASE CONNECTION AND DATA LOADING
# ==========================================================

def load_data():

    connection = get_connection()

    try:
        students = pd.read_sql_query("""
            SELECT
                s.student_id,
                s.name AS student_name,
                s.age,
                s.email,
                s.course_id,
                c.course_name
            FROM students s
            LEFT JOIN courses c
                ON s.course_id = c.course_id
        """, connection)

        marks = pd.read_sql_query("""
            SELECT
                m.mark_id,
                m.student_id,
                m.exam_id,
                m.marks_obtained,
                e.exam_name,
                e.max_marks,
                sub.subject_id,
                sub.subject_name,
                c.course_name
            FROM marks m
            JOIN examinations e
                ON m.exam_id = e.exam_id
            JOIN subjects sub
                ON e.subject_id = sub.subject_id
            JOIN courses c
                ON sub.course_id = c.course_id
        """, connection)

        attendance = pd.read_sql_query("""
            SELECT
                a.attendance_id,
                a.student_id,
                s.name AS student_name,
                s.course_id,
                c.course_name,
                a.subject_id,
                sub.subject_name,
                a.attendance_date,
                a.status
            FROM attendance a
            JOIN students s
                ON a.student_id = s.student_id
            JOIN courses c
                ON s.course_id = c.course_id
            JOIN subjects sub
                ON a.subject_id = sub.subject_id
        """, connection)

        subjects = pd.read_sql_query("""
            SELECT
                sub.subject_id,
                sub.subject_name,
                sub.course_id,
                c.course_name
            FROM subjects sub
            JOIN courses c
                ON sub.course_id = c.course_id
        """, connection)

        courses = pd.read_sql_query("""
            SELECT course_id, course_name, duration
            FROM courses
        """, connection)

    finally:
        connection.close()

    return students, marks, attendance, subjects, courses


# ==========================================================
# 3. GRADE CALCULATION
# ==========================================================

def calculate_grade(percentage):

    if pd.isna(percentage):
        return "Not Evaluated"

    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    else:
        return "F"


# ==========================================================
# 4. STUDENT PERFORMANCE ANALYSIS
# ==========================================================

def student_performance_analysis(students, marks):

    if marks.empty:
        performance = pd.DataFrame(columns=[
            "student_id", "total_exams", "total_marks",
            "maximum_marks", "average_percentage",
            "highest_percentage", "lowest_percentage"
        ])
    else:
        marks = marks.copy()

        marks["percentage"] = (
            marks["marks_obtained"] / marks["max_marks"]
        ) * 100

        performance = marks.groupby("student_id").agg(
            total_exams=("exam_id", "count"),
            total_marks=("marks_obtained", "sum"),
            maximum_marks=("max_marks", "sum"),
            average_percentage=("percentage", "mean"),
            highest_percentage=("percentage", "max"),
            lowest_percentage=("percentage", "min")
        ).reset_index()

    # Keep every student, including those without marks.
    result = students.merge(
        performance,
        on="student_id",
        how="left"
    )

    result["total_exams"] = (
        result["total_exams"].fillna(0).astype(int)
    )

    numeric_columns = [
        "total_marks", "maximum_marks",
        "average_percentage",
        "highest_percentage", "lowest_percentage"
    ]

    result[numeric_columns] = result[numeric_columns].fillna(0)

    result["grade"] = result["average_percentage"].apply(
        lambda x: calculate_grade(x) if x > 0 else "Not Evaluated"
    )

    result["result_status"] = result["grade"].apply(
        lambda x: "Pass" if x not in ["F", "Not Evaluated"] else
        ("Fail" if x == "F" else "Not Evaluated")
    )

    result = result.sort_values(
        by="average_percentage",
        ascending=False
    )

    return result


# ==========================================================
# 5. SUBJECT PERFORMANCE ANALYSIS
# ==========================================================

def subject_performance_analysis(subjects, marks):

    if marks.empty:
        result = subjects.copy()
        result["students_appeared"] = 0
        result["total_exams"] = 0
        result["average_percentage"] = 0
        result["highest_percentage"] = 0
        result["lowest_percentage"] = 0
        result["pass_percentage"] = 0
        return result

    marks = marks.copy()

    marks["percentage"] = (
        marks["marks_obtained"] / marks["max_marks"]
    ) * 100

    marks["passed"] = marks["percentage"] >= 50

    performance = marks.groupby(
        ["subject_id", "subject_name", "course_name"]
    ).agg(
        students_appeared=("student_id", "nunique"),
        total_exams=("exam_id", "count"),
        average_percentage=("percentage", "mean"),
        highest_percentage=("percentage", "max"),
        lowest_percentage=("percentage", "min"),
        pass_percentage=("passed", "mean")
    ).reset_index()

    performance["pass_percentage"] *= 100

    result = subjects.merge(
        performance.drop(columns=["subject_name", "course_name"]),
        on="subject_id",
        how="left"
    )

    result = result.fillna(0)

    return result.sort_values(
        "average_percentage",
        ascending=False
    )


# ==========================================================
# 6. COURSE PERFORMANCE ANALYSIS
# ==========================================================

def course_performance_analysis(students, performance):

    result = performance.groupby(
        ["course_id", "course_name"]
    ).agg(
        total_students=("student_id", "count"),
        students_evaluated=("total_exams", lambda x: (x > 0).sum()),
        average_percentage=("average_percentage", "mean"),
        highest_percentage=("highest_percentage", "max")
    ).reset_index()

    return result.sort_values(
        "average_percentage",
        ascending=False
    )


# ==========================================================
# 7. GRADE DISTRIBUTION
# ==========================================================

def grade_distribution_analysis(performance):

    evaluated = performance[
        performance["grade"] != "Not Evaluated"
    ]

    grade_order = ["A+", "A", "B", "C", "D", "F"]

    distribution = (
        evaluated["grade"]
        .value_counts()
        .reindex(grade_order, fill_value=0)
        .reset_index()
    )

    distribution.columns = ["grade", "student_count"]

    return distribution


# ==========================================================
# 8. STUDENT ATTENDANCE ANALYSIS
# ==========================================================

def student_attendance_analysis(students, attendance):

    if attendance.empty:
        summary = pd.DataFrame(columns=[
            "student_id", "total_classes",
            "present_classes", "absent_classes",
            "attendance_percentage"
        ])
    else:
        attendance = attendance.copy()

        attendance["is_present"] = (
            attendance["status"].str.lower() == "present"
        )

        summary = attendance.groupby("student_id").agg(
            total_classes=("attendance_id", "count"),
            present_classes=("is_present", "sum")
        ).reset_index()

        summary["absent_classes"] = (
            summary["total_classes"] - summary["present_classes"]
        )

        summary["attendance_percentage"] = (
            summary["present_classes"] /
            summary["total_classes"]
        ) * 100

    result = students.merge(
        summary,
        on="student_id",
        how="left"
    )

    attendance_columns = [
        "total_classes", "present_classes",
        "absent_classes", "attendance_percentage"
    ]

    result[attendance_columns] = (
        result[attendance_columns].fillna(0)
    )

    result["total_classes"] = result["total_classes"].astype(int)
    result["present_classes"] = result["present_classes"].astype(int)
    result["absent_classes"] = result["absent_classes"].astype(int)

    result["attendance_status"] = result.apply(
        lambda row:
        "No Records" if row["total_classes"] == 0
        else "Low Attendance" if row["attendance_percentage"] < 75
        else "Regular",
        axis=1
    )

    return result.sort_values(
        "attendance_percentage",
        ascending=True
    )


# ==========================================================
# 9. COURSE ATTENDANCE ANALYSIS
# ==========================================================

def course_attendance_analysis(courses, attendance):

    if attendance.empty:
        return pd.DataFrame(columns=[
            "course_name", "total_classes",
            "present_classes", "absent_classes",
            "attendance_percentage"
        ])

    attendance = attendance.copy()

    attendance["is_present"] = (
        attendance["status"].str.lower() == "present"
    )

    result = attendance.groupby("course_name").agg(
        total_classes=("attendance_id", "count"),
        present_classes=("is_present", "sum")
    ).reset_index()

    result["absent_classes"] = (
        result["total_classes"] - result["present_classes"]
    )

    result["attendance_percentage"] = (
        result["present_classes"] /
        result["total_classes"]
    ) * 100

    return result.sort_values("attendance_percentage")


# ==========================================================
# 10. TOP PERFORMERS
# ==========================================================

def top_performers_analysis(performance):

    evaluated = performance[
        performance["total_exams"] > 0
    ]

    return evaluated.nlargest(
        10, "average_percentage"
    )


# ==========================================================
# 11. EXPORT REPORTS
# ==========================================================

def export_reports(reports):

    for report_name, dataframe in reports.items():

        file_path = EXPORT_DIR / f"{report_name}.csv"

        dataframe.to_csv(
            file_path,
            index=False
        )

        print(f"Exported: {file_path.name}")


# ==========================================================
# 12. CHART GENERATION
# ==========================================================

def save_chart(filename):

    plt.tight_layout()

    plt.savefig(
        EXPORT_DIR / filename,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Chart generated: {filename}")


def generate_charts(performance, subject_data,
                    course_data, attendance_data,
                    grade_data):

    # Student performance
    evaluated = performance[
        performance["total_exams"] > 0
    ]

    if not evaluated.empty:

        plt.figure(figsize=(10, 5))

        plt.bar(
            evaluated["student_name"],
            evaluated["average_percentage"]
        )

        plt.title("Student Performance")
        plt.xlabel("Student")
        plt.ylabel("Average Percentage")
        plt.ylim(0, 100)
        plt.xticks(rotation=30)

        save_chart("student_performance.png")

    # Subject performance
    if not subject_data.empty:

        plt.figure(figsize=(10, 5))

        plt.bar(
            subject_data["subject_name"],
            subject_data["average_percentage"]
        )

        plt.title("Subject Performance")
        plt.xlabel("Subject")
        plt.ylabel("Average Percentage")
        plt.ylim(0, 100)
        plt.xticks(rotation=30)

        save_chart("subject_performance.png")

    # Course performance
    if not course_data.empty:

        plt.figure(figsize=(9, 5))

        plt.bar(
            course_data["course_name"],
            course_data["average_percentage"]
        )

        plt.title("Course Performance")
        plt.xlabel("Course")
        plt.ylabel("Average Percentage")
        plt.ylim(0, 100)
        plt.xticks(rotation=30)

        save_chart("course_performance.png")

    # Attendance comparison
    recorded_attendance = attendance_data[
        attendance_data["total_classes"] > 0
    ]

    if not recorded_attendance.empty:

        plt.figure(figsize=(10, 5))

        plt.bar(
            recorded_attendance["student_name"],
            recorded_attendance["attendance_percentage"]
        )

        plt.axhline(
            y=75,
            linestyle="--",
            label="75% Attendance Threshold"
        )

        plt.title("Student Attendance")
        plt.xlabel("Student")
        plt.ylabel("Attendance Percentage")
        plt.ylim(0, 100)
        plt.legend()
        plt.xticks(rotation=30)

        save_chart("student_attendance.png")

    # Grade distribution
    if not grade_data.empty:

        plt.figure(figsize=(8, 5))

        plt.bar(
            grade_data["grade"],
            grade_data["student_count"]
        )

        plt.title("Grade Distribution")
        plt.xlabel("Grade")
        plt.ylabel("Number of Students")

        save_chart("grade_distribution.png")


# ==========================================================
# 13. AUTOMATED INSIGHTS
# ==========================================================

def generate_insights(students, performance,
                      subject_data, course_data,
                      attendance_data):

    evaluated = performance[
        performance["total_exams"] > 0
    ]

    low_attendance = attendance_data[
        attendance_data["attendance_status"] == "Low Attendance"
    ]

    not_evaluated = performance[
        performance["grade"] == "Not Evaluated"
    ]

    print("\n" + "=" * 55)
    print("              ANALYTICS INSIGHTS")
    print("=" * 55)

    print(f"\nTotal Students: {len(students)}")
    print(f"Students Evaluated: {len(evaluated)}")
    print(f"Students Without Marks: {len(not_evaluated)}")

    if not evaluated.empty:

        topper = evaluated.iloc[0]

        print(
            f"\nTop Performer: {topper['student_name']}"
            f" ({topper['average_percentage']:.2f}%)"
        )

        print(
            f"Class Average: "
            f"{evaluated['average_percentage'].mean():.2f}%"
        )

        pass_count = (
            evaluated["result_status"] == "Pass"
        ).sum()

        pass_percentage = (
            pass_count / len(evaluated)
        ) * 100

        print(f"Pass Percentage: {pass_percentage:.2f}%")

    if not subject_data.empty:

        subjects_with_marks = subject_data[
            subject_data["students_appeared"] > 0
        ]

        if not subjects_with_marks.empty:

            best_subject = subjects_with_marks.iloc[0]

            print(
                f"\nBest Performing Subject: "
                f"{best_subject['subject_name']} "
                f"({best_subject['average_percentage']:.2f}%)"
            )

    if not course_data.empty:

        courses_with_marks = course_data[
            course_data["students_evaluated"] > 0
        ]

        if not courses_with_marks.empty:

            best_course = courses_with_marks.sort_values(
                "average_percentage",
                ascending=False
            ).iloc[0]

            print(
                f"Best Performing Course: "
                f"{best_course['course_name']} "
                f"({best_course['average_percentage']:.2f}%)"
            )

    print(
        f"\nStudents with Low Attendance (<75%): "
        f"{len(low_attendance)}"
    )

    if not low_attendance.empty:

        print(
            low_attendance[
                ["student_name", "attendance_percentage"]
            ].to_string(index=False)
        )

    print("=" * 55)


# ==========================================================
# 14. MAIN EXECUTION
# ==========================================================

def main():

    print("\nLoading College Management System data...")

    students, marks, attendance, subjects, courses = load_data()

    print("\nData loaded successfully.")

    print(f"Total Students: {len(students)}")
    print(f"Total Marks Records: {len(marks)}")
    print(f"Total Attendance Records: {len(attendance)}")

    # Run analyses
    student_data = student_performance_analysis(
        students, marks
    )

    subject_data = subject_performance_analysis(
        subjects, marks
    )

    course_data = course_performance_analysis(
        students, student_data
    )

    grade_data = grade_distribution_analysis(
        student_data
    )

    attendance_data = student_attendance_analysis(
        students, attendance
    )

    course_attendance_data = course_attendance_analysis(
        courses, attendance
    )

    top_performers = top_performers_analysis(
        student_data
    )

    # Display results
    print("\nSTUDENT PERFORMANCE")
    print(student_data.to_string(index=False))

    print("\nSUBJECT PERFORMANCE")
    print(subject_data.to_string(index=False))

    print("\nCOURSE PERFORMANCE")
    print(course_data.to_string(index=False))

    print("\nGRADE DISTRIBUTION")
    print(grade_data.to_string(index=False))

    print("\nSTUDENT ATTENDANCE")
    print(attendance_data.to_string(index=False))

    print("\nCOURSE ATTENDANCE")
    print(course_attendance_data.to_string(index=False))

    print("\nTOP 10 PERFORMERS")
    print(top_performers.to_string(index=False))

    # Export CSV files
    reports = {
        "student_performance": student_data,
        "subject_performance": subject_data,
        "course_performance": course_data,
        "grade_distribution": grade_data,
        "student_attendance": attendance_data,
        "course_attendance": course_attendance_data,
        "top_performers": top_performers
    }

    export_reports(reports)

    # Generate charts
    generate_charts(
        student_data,
        subject_data,
        course_data,
        attendance_data,
        grade_data
    )

    # Generate insights
    generate_insights(
        students,
        student_data,
        subject_data,
        course_data,
        attendance_data
    )

    print("\nAnalytics completed successfully.")
    print(f"Reports saved in: {EXPORT_DIR}")


if __name__ == "__main__":
    main()
