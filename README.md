
# College Management & Student Performance Analytics System

A Python-based application for managing college academic records and analysing student performance.

## Project Overview

The College Management System helps manage student information, courses, subjects, attendance, examinations and marks through a menu-driven Python application.

It also provides analytical reports to understand student performance, attendance and academic results.

## Features

- Student management: add, view and search student records
- Course management: manage college courses
- Subject management: manage subjects
- Attendance management: record and analyse student attendance
- Examination and marks management: record marks and calculate grades
- Student performance analytics using Pandas
- Data visualisation using Matplotlib
- Reusable utility functions for input validation and display
- Automated tests using Python's unittest framework
- CSV report generation

## Technologies Used

- Python
- SQLite
- SQL
- Pandas
- Matplotlib
- Git
- GitHub

## Project Structure

```text
College_Management_System/
│
├── database/       # Database connection and schema
├── modules/        # Application modules
├── utils/          # Reusable utility functions
├── tests/          # Automated tests
├── reports/        # Analytics and report generation
├── exports/        # Generated reports and charts
│
├── main.py         # Application entry point
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/lucifer060399/College_Management_System.git
```

### 2. Open the project folder

```bash
cd College_Management_System
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Run the following command from the project root:

```bash
python main.py
```

The application displays a menu through which users can access student, course, subject, attendance and examination management.

## Running Automated Tests

Run the tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary SQLite database and do not modify the project's main database.

## Generating Reports

Run the report modules from the project root:

```bash
python -m reports.student_performance_analysis
python -m reports.attendance_report
python -m reports.examination_report
python -m reports.college_summary
```

Generated report files are saved in the `exports/` folder.

## Development Status

Core application functionality, database integration, utility functions, automated tests and analytical report modules have been implemented.

The project can be extended with additional features and improvements.

## Future Enhancements

- Graphical user interface (GUI)
- User authentication and role-based access
- Additional analytical dashboards
- Database backup and recovery features

## Author

Python Development Project
