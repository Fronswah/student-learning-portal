"""Task 2, 4: Course, Enrollment and Assignment classes."""
from datetime import date

# Task 3 (extra credit): tuples for immutable values
GRADE_SCALE = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F"))


class Course:
    total_created = 0                                   # class attribute

    def __init__(self, *, code, title, credits, instructor_id, description="", course_id=None):
        self.id = course_id
        self.__code = ""
        self.__title = ""
        self.__credits = 1
        self.description = description or ""
        self.instructor_id = int(instructor_id)
        self.code = code
        self.title = title
        self.credits = credits
        Course.total_created += 1

    @property
    def code(self):
        return self.__code

    @code.setter
    def code(self, value):
        value = (value or "").strip().upper()
        if not value:
            raise ValueError("Course code is required.")
        self.__code = value

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Course title is required.")
        self.__title = value

    @property
    def credits(self):
        return self.__credits

    @credits.setter
    def credits(self, value):
        value = int(value)
        if not 1 <= value <= 12:
            raise ValueError("Credits must be between 1 and 12.")
        self.__credits = value

    @classmethod
    def courses_created(cls):
        return cls.total_created

    @staticmethod
    def format_code(raw):
        return "".join(raw.split()).upper()

    def __str__(self):
        return f"{self.code} - {self.title} ({self.credits} credits)"


class Enrollment:
    """Links a Student to a Course and stores the grade privately."""

    def __init__(self, *, student_id, course_id, grade=None, enrolled_on=None, enrollment_id=None):
        self.id = enrollment_id
        self.student_id = int(student_id)
        self.course_id = int(course_id)
        self.enrolled_on = enrolled_on or date.today()
        self.__grade = None
        self.grade = grade

    @property
    def grade(self):
        return self.__grade

    @grade.setter
    def grade(self, value):
        if value in (None, ""):
            self.__grade = None
            return
        value = float(value)
        if not 0 <= value <= 100:
            raise ValueError("Grade must be between 0 and 100.")
        self.__grade = value

    @property
    def letter(self):
        return Enrollment.grade_letter(self.grade)

    @staticmethod
    def grade_letter(score):
        if score is None:
            return "-"
        for threshold, letter in GRADE_SCALE:
            if score >= threshold:
                return letter
        return "F"


class Assignment:
    def __init__(self, *, course_id, title, due_date, max_score=100, assignment_id=None):
        self.id = assignment_id
        self.course_id = int(course_id)
        self.__title = ""
        self.__max_score = 100
        self.due_date = due_date
        self.title = title
        self.max_score = max_score

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Assignment title is required.")
        self.__title = value

    @property
    def max_score(self):
        return self.__max_score

    @max_score.setter
    def max_score(self, value):
        value = int(value)
        if value <= 0:
            raise ValueError("Maximum score must be positive.")
        self.__max_score = value

    def is_overdue(self, today=None):
        return self.due_date < (today or date.today())
