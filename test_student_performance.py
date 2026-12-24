import os
import tempfile
import unittest

import student_performance as sp


def make(roll_no, marks, name="Test"):
    student = {"roll_no": roll_no, "Name": name, "Branch": "DS"}
    student.update(zip(sp.SUBJECTS, marks))
    return student


class CalculationTests(unittest.TestCase):
    def test_original_records(self):
        rohit, mohit = sp.DEFAULT_STUDENTS
        self.assertEqual(sp.total_marks(rohit), 371)
        self.assertEqual(sp.average(rohit), 92.75)
        self.assertEqual(sp.percentage(mohit), 90.0)
        self.assertEqual(sp.grade(rohit), "A+")
        self.assertEqual(sp.grade(mohit), "A+")

    def test_grade_boundaries(self):
        for mark, expected in [(90, "A+"), (80, "A"), (70, "B+"),
                               (60, "B"), (50, "C"), (40, "D"), (39, "Fail")]:
            self.assertEqual(sp.grade(make(1, [mark] * 4)), expected)

    def test_one_failed_subject_fails_student(self):
        student = make(1, [100, 100, 39, 100])
        self.assertEqual(sp.check_result(student), "Fail")
        self.assertEqual(sp.advice(student), "Re-study: Excel")

    def test_ties_share_rank(self):
        students = [make(1, [50] * 4), make(2, [90] * 4), make(3, [90] * 4)]
        self.assertEqual([r for r, _ in sp.rank_students(students)], [1, 1, 3])

    def test_analysis(self):
        result = sp.subject_analysis(sp.DEFAULT_STUDENTS)
        self.assertEqual(result["SQL"]["average"], 87)
        self.assertEqual(result["SQL"]["toppers"], ["Mohit"])
        self.assertEqual(sp.subject_analysis([]), {})


class FileTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "data.json")

    def tearDown(self):
        self.folder.cleanup()

    def test_save_and_load(self):
        sp.save_students(sp.DEFAULT_STUDENTS, self.path)
        self.assertEqual(sp.load_students(self.path), sp.DEFAULT_STUDENTS)

    def test_bad_data_is_rejected(self):
        for bad in ([make(1, [101, 1, 1, 1])],
                    [make(1, [50] * 4), make(1, [60] * 4)],
                    [{"roll_no": 1}]):
            sp.save_students(bad, self.path)
            with self.assertRaises(ValueError):
                sp.load_students(self.path)

    def test_csv_export(self):
        sp.export_csv(sp.DEFAULT_STUDENTS, self.path)
        with open(self.path, encoding="utf-8") as file:
            lines = file.read().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("Rohit", lines[1])


if __name__ == "__main__":
    unittest.main()
