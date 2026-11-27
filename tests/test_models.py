"""Unit tests for the OOP model layer (no database needed).  Run: python -m unittest -v"""
import unittest
from datetime import date, timedelta

from slp.course import Assignment, Course, Enrollment
from slp.person import Instructor, Person, Student, TeachingAssistant
from slp.registry import Registry
from slp.resource import DocumentResource, LearningResource, QuizResource, VideoResource


def make_student(**over):
    data = dict(first_name="ada", last_name="kamara", email="ada@example.com",
                student_number="b1", programme="BICT", year_of_study=1)
    data.update(over)
    return Student(**data)


class PersonTests(unittest.TestCase):
    def test_person_is_abstract(self):
        with self.assertRaises(TypeError):
            Person(first_name="a", last_name="b", email="a@b.co")

    def test_encapsulation_validation(self):
        s = make_student()
        self.assertEqual(s.first_name, "Ada")
        with self.assertRaises(ValueError):
            s.email = "nope"
        with self.assertRaises(ValueError):
            s.year_of_study = 7
        self.assertFalse(hasattr(s, "__first_name"))

    def test_polymorphism(self):
        i = Instructor(first_name="x", last_name="y", email="x@y.co", department="ICT")
        self.assertIn("Student", make_student().describe_role())
        self.assertIn("Instructor", i.describe_role())

    def test_multiple_inheritance_mro_and_init_once(self):
        before = Person.people_created()
        ta = TeachingAssistant(first_name="t", last_name="a", email="t@a.co", student_number="x",
                               programme="BICT", department="ICT")
        self.assertEqual(Person.people_created(), before + 1)
        self.assertEqual([c.__name__ for c in TeachingAssistant.__mro__][:4],
                         ["TeachingAssistant", "Student", "Instructor", "Person"])
        self.assertTrue(ta.describe_role().startswith("Teaching Assistant"))


class CourseTests(unittest.TestCase):
    def test_grade_letters(self):
        self.assertEqual([Enrollment.grade_letter(x) for x in (95, 85, 75, 65, 10, None)],
                         ["A", "B", "C", "D", "F", "-"])

    def test_grade_validation(self):
        with self.assertRaises(ValueError):
            Enrollment(student_id=1, course_id=1, grade=101)

    def test_course_rules(self):
        with self.assertRaises(ValueError):
            Course(code="", title="t", credits=3, instructor_id=1)
        self.assertEqual(Course.format_code("prog 211"), "PROG211")

    def test_assignment_overdue(self):
        late = Assignment(course_id=1, title="a", due_date=date.today() - timedelta(days=1))
        self.assertTrue(late.is_overdue())


class ResourceTests(unittest.TestCase):
    def test_factory_and_polymorphism(self):
        kinds = {"video": VideoResource, "document": DocumentResource, "quiz": QuizResource}
        for kind, cls in kinds.items():
            r = LearningResource.create(kind, course_id=1, title="t", size_value=10)
            self.assertIsInstance(r, cls)
        self.assertEqual(LearningResource.create("document", course_id=1, title="t", size_value=5)
                         .estimated_minutes(), 10)

    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            LearningResource.create("podcast", course_id=1, title="t", size_value=1)


class RegistryTests(unittest.TestCase):
    def test_crud(self):
        reg = Registry("Courses")
        c = Course(code="A1", title="One", credits=1, instructor_id=1, course_id=1)
        reg.add(c)
        self.assertIn(1, reg)
        reg.update(Course(code="A1", title="Uno", credits=2, instructor_id=1, course_id=1))
        self.assertEqual(reg.get(1).title, "Uno")
        reg.delete(1)
        self.assertEqual(len(reg), 0)
        self.assertIn("Courses (0)", reg.display())


if __name__ == "__main__":
    unittest.main()
