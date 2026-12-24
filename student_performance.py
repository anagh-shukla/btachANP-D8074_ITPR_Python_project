"""Student Performance Record System.

A menu-driven program to add, view, update, delete and analyse student marks.
Uses only the Python standard library.
"""

import csv
import json
import os

DATA_FILE = "students.json"
REPORT_FILE = "report.csv"
SUBJECTS = ["Python", "SQL", "Excel", "PowerBi"]
MAX_MARKS = 100
PASS_MARKS = 40

DEFAULT_STUDENTS = [
    {"roll_no": 1101, "Name": "Rohit", "Branch": "Data science",
     "Python": 89, "SQL": 85, "Excel": 98, "PowerBi": 99},
    {"roll_no": 1102, "Name": "Mohit", "Branch": "Data science",
     "Python": 81, "SQL": 89, "Excel": 94, "PowerBi": 96},
]


# ---------- Calculations ----------

def total_marks(student):
    return sum(student[subject] for subject in SUBJECTS)


def average(student):
    return total_marks(student) / len(SUBJECTS)


def percentage(student):
    return total_marks(student) / (MAX_MARKS * len(SUBJECTS)) * 100


def failed_subjects(student):
    return [s for s in SUBJECTS if student[s] < PASS_MARKS]


def check_result(student):
    return "Fail" if failed_subjects(student) else "Pass"


def grade(student):
    if check_result(student) == "Fail":
        return "Fail"
    avg = average(student)
    if avg >= 90:
        return "A+"
    if avg >= 80:
        return "A"
    if avg >= 70:
        return "B+"
    if avg >= 60:
        return "B"
    if avg >= 50:
        return "C"
    return "D"


def advice(student):
    """Tell the student which subject needs attention."""
    failed = failed_subjects(student)
    if failed:
        return "Re-study: " + ", ".join(failed)
    lowest = min(student[s] for s in SUBJECTS)
    if lowest == MAX_MARKS:
        return "Full marks in every subject"
    weakest = [s for s in SUBJECTS if student[s] == lowest]
    return "Improve: " + ", ".join(weakest)


def rank_students(students):
    """Return (rank, student) pairs, highest total first.

    Students with equal totals share a rank (1, 1, 3 ...).
    """
    ordered = sorted(students, key=total_marks, reverse=True)
    ranked = []
    for position, student in enumerate(ordered, start=1):
        if ranked and total_marks(student) == total_marks(ranked[-1][1]):
            position = ranked[-1][0]
        ranked.append((position, student))
    return ranked


def subject_analysis(students):
    """Return average, highest, lowest and toppers for each subject."""
    analysis = {}
    if not students:
        return analysis
    for subject in SUBJECTS:
        marks = [s[subject] for s in students]
        highest = max(marks)
        analysis[subject] = {
            "average": sum(marks) / len(marks),
            "highest": highest,
            "lowest": min(marks),
            "toppers": [s["Name"] for s in students if s[subject] == highest],
        }
    return analysis


def find_student(students, roll_no):
    for student in students:
        if student["roll_no"] == roll_no:
            return student
    return None


# ---------- File handling ----------

def is_valid_record(record):
    if not isinstance(record, dict):
        return False
    if type(record.get("roll_no")) is not int or record["roll_no"] <= 0:
        return False
    for field in ("Name", "Branch"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            return False
    for subject in SUBJECTS:
        mark = record.get(subject)
        if type(mark) not in (int, float) or not 0 <= mark <= MAX_MARKS:
            return False
    return True


def load_students(path=DATA_FILE):
    """Load saved records. Use the sample records on the first run."""
    if not os.path.exists(path):
        return [dict(s) for s in DEFAULT_STUDENTS]
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list) or not all(map(is_valid_record, data)):
        raise ValueError("file contains invalid student records")
    if len({s["roll_no"] for s in data}) != len(data):
        raise ValueError("file contains duplicate roll numbers")
    return data


def save_students(students, path=DATA_FILE):
    # Write to a temporary file first so a crash cannot damage the old data.
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=4)
    os.replace(temp_path, path)


def export_csv(students, path=REPORT_FILE):
    headers = (["Rank", "roll_no", "Name", "Branch"] + SUBJECTS
               + ["Total", "Percentage", "Result", "Grade"])
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        for rank, student in rank_students(students):
            row = {key: student[key]
                   for key in ["roll_no", "Name", "Branch"] + SUBJECTS}
            row.update(Rank=rank, Total=total_marks(student),
                       Percentage=round(percentage(student), 2),
                       Result=check_result(student), Grade=grade(student))
            writer.writerow(row)


# ---------- Input helpers ----------

def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def read_roll_no(prompt="Roll no: "):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Enter a positive whole number.")


def read_marks(subject):
    while True:
        try:
            value = float(input(f"{subject} marks (0-{MAX_MARKS}): "))
            if 0 <= value <= MAX_MARKS:
                return int(value) if value.is_integer() else value
        except ValueError:
            pass
        print(f"Enter a number from 0 to {MAX_MARKS}.")


# ---------- Menu actions ----------

def print_record(student):
    print("=" * 40)
    print("Student Roll no :", student["roll_no"])
    print("Student Name    :", student["Name"])
    print("Branch          :", student["Branch"])
    for subject in SUBJECTS:
        print(f"{subject:<16}: {student[subject]}")
    print("Total Marks     :", round(total_marks(student), 2))
    print(f"Average Marks   : {average(student):.2f}")
    print(f"Percentage      : {percentage(student):.2f}%")
    print("Result          :", check_result(student))
    print("Grade           :", grade(student))
    print("Advice          :", advice(student))
    print("=" * 40)


def view_all(students):
    if not students:
        print("No records found.")
    for student in students:
        print_record(student)


def add_student(students):
    roll_no = read_roll_no()
    if find_student(students, roll_no):
        print("That roll number already exists.")
        return False
    student = {"roll_no": roll_no,
               "Name": read_text("Name: "),
               "Branch": read_text("Branch: ")}
    for subject in SUBJECTS:
        student[subject] = read_marks(subject)
    students.append(student)
    print("Student added.")
    return True


def ask_for_student(students):
    student = find_student(students, read_roll_no())
    if student is None:
        print("Student not found.")
    return student


def search_student(students):
    student = ask_for_student(students)
    if student:
        print_record(student)


def update_marks(students):
    student = ask_for_student(students)
    if not student:
        return False
    print("Enter new marks for", student["Name"])
    # Collect all marks first so a cancelled entry changes nothing.
    new_marks = {subject: read_marks(subject) for subject in SUBJECTS}
    student.update(new_marks)
    print("Marks updated.")
    return True


def delete_student(students):
    student = ask_for_student(students)
    if not student:
        return False
    answer = input(f"Delete {student['Name']}? (y/n): ").strip().lower()
    if answer != "y":
        print("Nothing deleted.")
        return False
    students.remove(student)
    print("Student deleted.")
    return True


def show_ranking(students):
    if not students:
        print("No records found.")
        return
    print(f"{'Rank':<6}{'Roll':<8}{'Name':<15}{'Total':<8}{'Grade'}")
    for rank, student in rank_students(students):
        print(f"{rank:<6}{student['roll_no']:<8}{student['Name']:<15}"
              f"{round(total_marks(student), 2):<8}{grade(student)}")


def show_analysis(students):
    if not students:
        print("No records found.")
        return
    for subject, info in subject_analysis(students).items():
        print(f"{subject}: average {info['average']:.2f}, "
              f"highest {info['highest']}, lowest {info['lowest']}, "
              f"topper(s): {', '.join(info['toppers'])}")
    passed = sum(check_result(s) == "Pass" for s in students)
    print(f"Pass percentage: {passed / len(students) * 100:.2f}%")


MENU = """
===== Student Performance Record =====
1. View all students
2. Add student
3. Search by roll number
4. Update marks
5. Delete student
6. Rank list
7. Subject-wise analysis
8. Export report to CSV
0. Exit"""


def main():
    try:
        students = load_students()
    except (OSError, ValueError) as error:
        print(f"Could not load {DATA_FILE}: {error}")
        print("Fix or rename the file, then run the program again.")
        return

    views = {"1": view_all, "3": search_student,
             "6": show_ranking, "7": show_analysis}
    changes = {"2": add_student, "4": update_marks, "5": delete_student}

    try:
        while True:
            print(MENU)
            choice = input("Enter choice: ").strip()
            if choice == "0":
                break
            try:
                if choice in views:
                    views[choice](students)
                elif choice in changes:
                    if changes[choice](students):
                        save_students(students)
                elif choice == "8":
                    export_csv(students)
                    print("Report saved to", REPORT_FILE)
                else:
                    print("Invalid choice.")
            except OSError as error:
                print("File error:", error)
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
