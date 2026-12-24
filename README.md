# Student Performance Record

A menu-driven Python program that records student marks and analyses performance.

## Features

- View, add, search, update and delete student records
- Total, average, percentage, pass/fail result and grade
- Advice showing the subject a student should work on
- Rank list (equal totals share a rank)
- Subject-wise average, highest, lowest and toppers, plus pass percentage
- Records saved in `students.json`
- Report export to `report.csv` (opens in Excel)
- Input validation and unit tests

## How to run

Requires Python 3.8 or later. No extra libraries are needed.

    python student_performance.py

## How to test

    python -m unittest -v

## Grading rules

A student needs at least 40 in every subject to pass.

| Average | Grade |
|---|---|
| 90 and above | A+ |
| 80 to below 90 | A |
| 70 to below 80 | B+ |
| 60 to below 70 | B |
| 50 to below 60 | C |
| 40 to below 50 | D |
