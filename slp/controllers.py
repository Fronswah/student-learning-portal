"""Controllers connect GUI <-> in-memory Registry <-> PostgreSQL.

Every controller implements the same abstract interface (polymorphism), so a
single generic GUI tab can drive Students, Instructors, Courses, Enrollments,
Assignments and Resources.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Callable, Optional

import psycopg2

from .course import Assignment, Course, Enrollment
from .database import Database
from .person import Instructor, Student
from .registry import Registry
from .resource import LearningResource


@dataclass
class FieldSpec:
    key: str
    label: str
    kind: str = "text"                    # text | int | float | date | combo | multiline
    required: bool = True
    choices: Optional[Callable] = None    # callable -> [(value, label), ...]
    static_choices: tuple = ()            # fixed (value, label) pairs
    minimum: int = 0
    maximum: int = 100000


class PortalError(Exception):
    """User-friendly error raised by controllers."""


class EntityController(ABC):
    title = ""
    table = ""
    pk = ""
    columns = ()                          # table headers shown in the GUI
    fields = ()                           # FieldSpec tuple used to build the form

    def __init__(self, context):
        self.ctx = context
        self.db: Database = context.db
        self.registry = Registry(self.title)

    # ---- template methods every subclass must supply ----
    @abstractmethod
    def build(self, data, entity_id=None):
        """Create a domain object from form data (validation happens in the model)."""

    @abstractmethod
    def to_params(self, obj):
        """Return (column_names, values) for INSERT/UPDATE."""

    @abstractmethod
    def from_row(self, row):
        """Create a domain object from a database row."""

    @abstractmethod
    def row(self, obj):
        """Return table cells for the GUI."""

    @abstractmethod
    def form_values(self, obj):
        """Return {field_key: value} to populate the form for editing."""

    # ---- shared CRUD behaviour ----
    def load(self):
        self.registry.clear()
        for r in self.db.query(f"SELECT * FROM {self.table} ORDER BY {self.pk}"):
            self.registry.add(self.from_row(r))

    def rows(self, text=""):
        items = self.registry.all()
        cells = [(item.id, [str(c) for c in self.row(item)]) for item in items]
        if text:
            needle = text.lower()
            cells = [(i, c) for i, c in cells if any(needle in x.lower() for x in c)]
        return cells

    def create(self, data):
        obj = self.build(data)
        cols, vals = self.to_params(obj)
        sql = (f"INSERT INTO {self.table} ({', '.join(cols)}) "
               f"VALUES ({', '.join(['%s'] * len(cols))}) RETURNING {self.pk}")
        try:
            obj.id = self.db.query(sql, vals)[0][self.pk]
        except psycopg2.Error as exc:
            raise PortalError(self._friendly(exc)) from exc
        self.registry.add(obj)
        return obj

    def update(self, entity_id, data):
        if entity_id not in self.registry:
            raise PortalError("Select a record first.")
        obj = self.build(data, entity_id)
        obj.id = entity_id
        cols, vals = self.to_params(obj)
        sql = (f"UPDATE {self.table} SET {', '.join(c + ' = %s' for c in cols)} "
               f"WHERE {self.pk} = %s")
        try:
            self.db.execute(sql, vals + (entity_id,))
        except psycopg2.Error as exc:
            raise PortalError(self._friendly(exc)) from exc
        self.registry.update(obj)
        return obj

    def delete(self, entity_id):
        if entity_id not in self.registry:
            raise PortalError("Select a record first.")
        try:
            self.db.execute(f"DELETE FROM {self.table} WHERE {self.pk} = %s", (entity_id,))
        except psycopg2.Error as exc:
            raise PortalError(self._friendly(exc)) from exc
        self.registry.delete(entity_id)
        self.ctx.reload_all()             # cascades may have removed related rows

    @staticmethod
    def _friendly(exc):
        code = getattr(exc, "pgcode", "")
        if code == "23505":
            return "That record already exists (duplicate value)."
        if code == "23503":
            return "This record is linked to other data and cannot be changed or removed."
        if code == "23514":
            return "A value is outside the allowed range."
        return f"Database error: {str(exc).splitlines()[0]}"


# ------------------------------------------------------------------ Students
class StudentController(EntityController):
    title, table, pk = "Students", "students", "student_id"
    columns = ("ID", "Student No.", "First name", "Last name", "Email", "Programme", "Year")
    fields = (
        FieldSpec("student_number", "Student number"),
        FieldSpec("first_name", "First name"),
        FieldSpec("last_name", "Last name"),
        FieldSpec("email", "Email"),
        FieldSpec("programme", "Programme"),
        FieldSpec("year_of_study", "Year of study", "int", minimum=1, maximum=6),
    )

    def build(self, d, entity_id=None):
        return Student(person_id=entity_id, **d)

    def to_params(self, s):
        return (["student_number", "first_name", "last_name", "email", "programme", "year_of_study"],
                (s.student_number, s.first_name, s.last_name, s.email, s.programme, s.year_of_study))

    def from_row(self, r):
        return Student(person_id=r["student_id"], student_number=r["student_number"],
                       first_name=r["first_name"], last_name=r["last_name"], email=r["email"],
                       programme=r["programme"], year_of_study=r["year_of_study"])

    def row(self, s):
        return [s.id, s.student_number, s.first_name, s.last_name, s.email, s.programme, s.year_of_study]

    def form_values(self, s):
        return dict(student_number=s.student_number, first_name=s.first_name, last_name=s.last_name,
                    email=s.email, programme=s.programme, year_of_study=s.year_of_study)


# --------------------------------------------------------------- Instructors
class InstructorController(EntityController):
    title, table, pk = "Instructors", "instructors", "instructor_id"
    columns = ("ID", "First name", "Last name", "Email", "Department")
    fields = (
        FieldSpec("first_name", "First name"),
        FieldSpec("last_name", "Last name"),
        FieldSpec("email", "Email"),
        FieldSpec("department", "Department"),
    )

    def build(self, d, entity_id=None):
        return Instructor(person_id=entity_id, **d)

    def to_params(self, i):
        return (["first_name", "last_name", "email", "department"],
                (i.first_name, i.last_name, i.email, i.department))

    def from_row(self, r):
        return Instructor(person_id=r["instructor_id"], first_name=r["first_name"],
                          last_name=r["last_name"], email=r["email"], department=r["department"])

    def row(self, i):
        return [i.id, i.first_name, i.last_name, i.email, i.department]

    def form_values(self, i):
        return dict(first_name=i.first_name, last_name=i.last_name, email=i.email, department=i.department)


# ------------------------------------------------------------------- Courses
class CourseController(EntityController):
    title, table, pk = "Courses", "courses", "course_id"
    columns = ("ID", "Code", "Title", "Credits", "Instructor", "Description")

    def __init__(self, context):
        super().__init__(context)
        self.fields = (
            FieldSpec("code", "Course code"),
            FieldSpec("title", "Title"),
            FieldSpec("credits", "Credits", "int", minimum=1, maximum=12),
            FieldSpec("instructor_id", "Instructor", "combo", choices=context.instructor_choices),
            FieldSpec("description", "Description", "multiline", required=False),
        )

    def build(self, d, entity_id=None):
        return Course(course_id=entity_id, **d)

    def to_params(self, c):
        return (["code", "title", "credits", "description", "instructor_id"],
                (c.code, c.title, c.credits, c.description, c.instructor_id))

    def from_row(self, r):
        return Course(course_id=r["course_id"], code=r["code"], title=r["title"], credits=r["credits"],
                      description=r["description"], instructor_id=r["instructor_id"])

    def row(self, c):
        inst = self.ctx.instructors.registry.get(c.instructor_id)
        return [c.id, c.code, c.title, c.credits, inst.full_name if inst else "?", c.description]

    def form_values(self, c):
        return dict(code=c.code, title=c.title, credits=c.credits,
                    instructor_id=c.instructor_id, description=c.description)


# --------------------------------------------------------------- Enrollments
class EnrollmentController(EntityController):
    title, table, pk = "Enrollments and Grades", "enrollments", "enrollment_id"
    columns = ("ID", "Student", "Course", "Enrolled on", "Grade", "Letter")

    def __init__(self, context):
        super().__init__(context)
        self.fields = (
            FieldSpec("student_id", "Student", "combo", choices=context.student_choices),
            FieldSpec("course_id", "Course", "combo", choices=context.course_choices),
            FieldSpec("enrolled_on", "Enrolled on", "date"),
            FieldSpec("grade", "Grade (0-100)", "float", required=False),
        )

    def build(self, d, entity_id=None):
        return Enrollment(enrollment_id=entity_id, **d)

    def to_params(self, e):
        return (["student_id", "course_id", "enrolled_on", "grade"],
                (e.student_id, e.course_id, e.enrolled_on, e.grade))

    def from_row(self, r):
        grade = float(r["grade"]) if r["grade"] is not None else None
        return Enrollment(enrollment_id=r["enrollment_id"], student_id=r["student_id"],
                          course_id=r["course_id"], enrolled_on=r["enrolled_on"], grade=grade)

    def row(self, e):
        s = self.ctx.students.registry.get(e.student_id)
        c = self.ctx.courses.registry.get(e.course_id)
        return [e.id, s.full_name if s else "?", c.code if c else "?", e.enrolled_on,
                "" if e.grade is None else f"{e.grade:.1f}", e.letter]

    def form_values(self, e):
        return dict(student_id=e.student_id, course_id=e.course_id,
                    enrolled_on=e.enrolled_on, grade=e.grade)


# --------------------------------------------------------------- Assignments
class AssignmentController(EntityController):
    title, table, pk = "Assignments", "assignments", "assignment_id"
    columns = ("ID", "Course", "Title", "Due date", "Max score", "Status")

    def __init__(self, context):
        super().__init__(context)
        self.fields = (
            FieldSpec("course_id", "Course", "combo", choices=context.course_choices),
            FieldSpec("title", "Title"),
            FieldSpec("due_date", "Due date", "date"),
            FieldSpec("max_score", "Max score", "int", minimum=1, maximum=1000),
        )

    def build(self, d, entity_id=None):
        return Assignment(assignment_id=entity_id, **d)

    def to_params(self, a):
        return (["course_id", "title", "due_date", "max_score"],
                (a.course_id, a.title, a.due_date, a.max_score))

    def from_row(self, r):
        return Assignment(assignment_id=r["assignment_id"], course_id=r["course_id"], title=r["title"],
                          due_date=r["due_date"], max_score=r["max_score"])

    def row(self, a):
        c = self.ctx.courses.registry.get(a.course_id)
        return [a.id, c.code if c else "?", a.title, a.due_date, a.max_score,
                "Overdue" if a.is_overdue() else "Open"]

    def form_values(self, a):
        return dict(course_id=a.course_id, title=a.title, due_date=a.due_date, max_score=a.max_score)


# ----------------------------------------------------------------- Resources
class ResourceController(EntityController):
    title, table, pk = "Learning Resources", "resources", "resource_id"
    columns = ("ID", "Course", "Type", "Title", "Summary", "Est. minutes")

    def __init__(self, context):
        super().__init__(context)
        self.fields = (
            FieldSpec("course_id", "Course", "combo", choices=context.course_choices),
            FieldSpec("kind", "Type", "combo",
                      static_choices=(("video", "Video (minutes)"), ("document", "Document (pages)"),
                                      ("quiz", "Quiz (questions)"))),
            FieldSpec("title", "Title"),
            FieldSpec("size_value", "Minutes / pages / questions", "int", minimum=1, maximum=100000),
            FieldSpec("link", "Link (optional)", required=False),
        )

    def build(self, d, entity_id=None):
        d = dict(d)
        kind = d.pop("kind")
        return LearningResource.create(kind, resource_id=entity_id, **d)

    def to_params(self, r):
        return (["course_id", "kind", "title", "size_value", "link"],
                (r.course_id, r.kind, r.title, r.size_value, r.link))

    def from_row(self, r):
        return LearningResource.create(r["kind"], resource_id=r["resource_id"], course_id=r["course_id"],
                                       title=r["title"], size_value=r["size_value"], link=r["link"])

    def row(self, r):
        c = self.ctx.courses.registry.get(r.course_id)
        return [r.id, c.code if c else "?", r.kind.title(), r.title, r.summary(), r.estimated_minutes()]

    def form_values(self, r):
        return dict(course_id=r.course_id, kind=r.kind, title=r.title,
                    size_value=r.size_value, link=r.link)


# ------------------------------------------------------------------- Context
class PortalContext:
    """Owns the database connection and all controllers (simple service locator)."""

    def __init__(self, db: Database):
        self.db = db
        self.students = StudentController(self)
        self.instructors = InstructorController(self)
        self.courses = CourseController(self)
        self.enrollments = EnrollmentController(self)
        self.assignments = AssignmentController(self)
        self.resources = ResourceController(self)
        self.all_controllers = (self.students, self.instructors, self.courses,
                                self.enrollments, self.assignments, self.resources)

    def reload_all(self):
        for controller in self.all_controllers:
            controller.load()

    def instructor_choices(self):
        return [(i.id, i.full_name) for i in self.instructors.registry.all()]

    def student_choices(self):
        return [(s.id, f"{s.student_number} - {s.full_name}") for s in self.students.registry.all()]

    def course_choices(self):
        return [(c.id, f"{c.code} - {c.title}") for c in self.courses.registry.all()]

    def course_summary(self):
        return self.db.query("SELECT code, title, instructor, students_enrolled, average_grade "
                             "FROM v_course_summary ORDER BY code")

    def totals(self):
        return {c.title: len(c.registry) for c in self.all_controllers}
