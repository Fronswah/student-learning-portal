"""Integration tests against PostgreSQL (skipped automatically if it is not reachable).

WARNING: these tests run schema.sql, which DROPS and recreates all portal tables.
Point SLP_DB_NAME at a throw-away database.
"""
import unittest

from slp.controllers import PortalContext, PortalError
from slp.database import Database


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = Database()
        try:
            cls.db.connect()
        except Exception as exc:
            raise unittest.SkipTest(f"PostgreSQL not available: {exc}")

    def setUp(self):
        self.db.run_script("schema.sql")
        self.ctx = PortalContext(self.db)
        self.ctx.reload_all()

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def _instructor(self):
        return self.ctx.instructors.create(dict(first_name="a", last_name="b",
                                                email="a@b.co", department="ICT"))

    def test_crud_student(self):
        c = self.ctx.students
        s = c.create(dict(student_number="s1", first_name="x", last_name="y",
                          email="x@y.co", programme="BICT", year_of_study=1))
        self.assertIsNotNone(s.id)
        c.update(s.id, dict(student_number="s1", first_name="x", last_name="y",
                            email="x@y.co", programme="BICT", year_of_study=2))
        self.assertEqual(self.db.query("SELECT year_of_study FROM students")[0]["year_of_study"], 2)
        c.delete(s.id)
        self.assertEqual(len(c.registry), 0)

    def test_duplicate_is_friendly_error(self):
        data = dict(first_name="a", last_name="b", email="a@b.co", department="ICT")
        self.ctx.instructors.create(data)
        with self.assertRaises(PortalError):
            self.ctx.instructors.create(data)

    def test_restrict_delete_instructor_with_course(self):
        inst = self._instructor()
        self.ctx.courses.create(dict(code="c1", title="t", credits=3, instructor_id=inst.id, description=""))
        with self.assertRaises(PortalError):
            self.ctx.instructors.delete(inst.id)

    def test_grade_trigger_writes_audit(self):
        inst = self._instructor()
        course = self.ctx.courses.create(dict(code="c1", title="t", credits=3, instructor_id=inst.id, description=""))
        stu = self.ctx.students.create(dict(student_number="s1", first_name="x", last_name="y",
                                            email="x@y.co", programme="BICT", year_of_study=1))
        from datetime import date
        enr = self.ctx.enrollments.create(dict(student_id=stu.id, course_id=course.id,
                                               enrolled_on=date.today(), grade=50.0))
        self.ctx.enrollments.update(enr.id, dict(student_id=stu.id, course_id=course.id,
                                                 enrolled_on=date.today(), grade=70.0))
        audit = self.db.query("SELECT old_grade, new_grade FROM grade_audit")
        self.assertEqual(len(audit), 1)
        self.assertEqual(float(audit[0]["new_grade"]), 70.0)


if __name__ == "__main__":
    unittest.main()
