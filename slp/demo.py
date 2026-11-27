"""Live demonstrations of the OOP concepts (shown in the GUI 'OOP Showcase' tab
and runnable from the command line:  python -m slp.demo)."""
from datetime import date

from .course import Course, Enrollment, GRADE_SCALE
from .person import Instructor, Person, Student, TeachingAssistant
from .registry import Registry
from .resource import LearningResource


def _people():
    student = Student(first_name="aminata", last_name="sesay", email="aminata@example.com",
                      student_number="bict002", programme="BICT", year_of_study=1)
    instructor = Instructor(first_name="amandus", last_name="coker", email="coker@example.edu",
                            department="ICT")
    ta = TeachingAssistant(first_name="francis", last_name="amara", email="francis@example.com",
                           student_number="bict001", programme="BICT", year_of_study=1,
                           department="ICT")
    return student, instructor, ta


def classes_and_objects():
    c = Course(code=Course.format_code("prog 211"), title="Object-Oriented Programming 1",
               credits=4, instructor_id=1)
    e = Enrollment(student_id=1, course_id=1, grade=88.5, enrolled_on=date(2026, 9, 14))
    return "\n".join([
        "TASK 2 - CLASSES & OBJECTS",
        f"Instance method / object : {c}",
        f"Class method             : Course.courses_created() = {Course.courses_created()}",
        f"Static method            : Course.format_code('prog 211') = '{Course.format_code('prog 211')}'",
        f"Static method            : Enrollment.grade_letter(88.5) = '{Enrollment.grade_letter(88.5)}'",
        f"Object interaction       : enrollment grade {e.grade} -> letter {e.letter}",
    ])


def data_structures():
    reg = Registry("Demo courses")
    for i, (code, title) in enumerate([("PROG211", "OOP 1"), ("DCOMP337", "Database 2")], 1):
        reg.add(Course(code=code, title=title, credits=3, instructor_id=1, course_id=i))
    updated = Course(code="PROG211", title="OOP 1 (updated)", credits=4, instructor_id=1, course_id=1)
    reg.update(updated)
    reg.delete(2)
    return "\n".join([
        "TASK 3 - DATA STRUCTURES",
        "dict-backed Registry: add x2, update #1, delete #2",
        reg.display(),
        f"Immutable tuple GRADE_SCALE = {GRADE_SCALE}",
    ])


def encapsulation():
    student, _, _ = _people()
    lines = ["TASK 4 - ENCAPSULATION",
             f"student.first_name (property getter) -> {student.first_name}",
             f"Private attribute hidden (name-mangled): hasattr(student,'__first_name') = "
             f"{hasattr(student, '__first_name')}"]
    for label, action in (("year_of_study = 9", lambda: setattr(student, "year_of_study", 9)),
                          ("email = 'not-an-email'", lambda: setattr(student, "email", "not-an-email"))):
        try:
            action()
        except ValueError as exc:
            lines.append(f"student.{label} -> ValueError: {exc}")
    student.year_of_study = 2
    lines.append(f"student.year_of_study = 2 -> accepted ({student.year_of_study})")
    return "\n".join(lines)


def inheritance():
    student, instructor, ta = _people()
    mro = " -> ".join(cls.__name__ for cls in TeachingAssistant.__mro__)
    return "\n".join([
        "TASK 5 - INHERITANCE",
        "Single / hierarchical: Student(Person) and Instructor(Person)",
        f"  {student.describe_role()}",
        f"  {instructor.describe_role()}",
        "Multiple (diamond): TeachingAssistant(Student, Instructor)",
        f"  MRO: {mro}",
        f"  {ta.describe_role()}",
        "super() chain: every __init__ calls super().__init__(**kwargs), so Person runs once.",
        f"People objects created so far: Person.people_created() = {Person.people_created()}",
    ])


def polymorphism():
    student, instructor, ta = _people()
    lines = ["TASK 6 - POLYMORPHISM & ABSTRACT CLASSES",
             "Same call, different behaviour - person.dashboard_summary():"]
    lines += [f"  {type(p).__name__:<16}-> {p.dashboard_summary()}" for p in (student, instructor, ta)]
    try:
        Person(first_name="a", last_name="b", email="a@b.co")
    except TypeError as exc:
        lines.append(f"Person() is abstract -> TypeError: {exc}")
    lines.append("Same call, different behaviour - resource.estimated_minutes():")
    for kind, size in (("video", 25), ("document", 18), ("quiz", 10)):
        r = LearningResource.create(kind, course_id=1, title=f"Sample {kind}", size_value=size)
        lines.append(f"  {type(r).__name__:<17}-> {r.summary():<38} = {r.estimated_minutes()} min")
    return "\n".join(lines)


DEMOS = (("Classes & Objects", classes_and_objects), ("Data Structures", data_structures),
         ("Encapsulation", encapsulation), ("Inheritance", inheritance),
         ("Polymorphism", polymorphism))

if __name__ == "__main__":
    for _, func in DEMOS:
        print(func(), end="\n\n")
