# College Management & Student Performance Analytics System



## Project Overview

A Python-based application designed to manage college student records, attendance, examination marks, and academic performance.



The system aims to simplify academic record management and provide useful insights into student performance.



## Objectives

- Manage student information.

- Manage courses and subjects.

- Track student attendance.

- Record examination marks.

- Calculate grades and academic performance.

- Generate analytical reports.



## Technologies

- Python

- SQLite

- SQL

- Pandas

- Matplotlib

- Git

- GitHub



## Project Structure

```text

College\_Management\_System/

├── database/

├── modules/

├── reports/

├── utils/

├── tests/

├── exports/

├── main.py

├── README.md

├── requirements.txt

└── .gitignore

```



## Development Status

Project setup in progress.



## Future Enhancements

- Student performance dashboards.

- Automated report generation.

- Data export functionality.

- Application GUI.



## Author

Python Development Project


## Utilities, Tests, and Reports

### Utility functions

The `utils/` package contains reusable validation and display helpers:

- `input_validation.py`: checks names, email addresses, ages, dates, and attendance status.
- `helpers.py`: formats percentages and console section headings.

These helpers are available for reuse by application modules. They are kept separate so existing menu operations are not changed unexpectedly.

### Run automated tests

From the project root, run:

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary SQLite database. They do not modify the project's `college_management.db` file.

### Generate reports

Run each report from the project root:

```bash
python -m reports.student_performance_analysis
python -m reports.attendance_report
python -m reports.examination_report
python -m reports.college_summary
```

The reports use the existing SQLite database and save CSV outputs in `exports/`.

### Report modules

- `student_performance_analysis.py`: student, subject, course, attendance and grade analytics with charts.
- `attendance_report.py`: student-wise and course-wise attendance summaries.
- `examination_report.py`: examination details, percentages, grades and student result summaries.
- `college_summary.py`: overall record counts and course-wise enrollment/subject counts.

Generated CSV and PNG files are local outputs and are excluded from Git tracking by `.gitignore`.
