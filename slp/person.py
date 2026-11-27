"""Task 2, 4, 5, 6: Person hierarchy (abstract base, single + multiple inheritance)."""
import re
from abc import ABC, abstractmethod


class Person(ABC):
    """Abstract base class for every human actor in the portal (Task 6)."""

    _EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
    _people_created = 0                      # class attribute (shared state)

    def __init__(self, *, first_name, last_name, email, person_id=None, **kwargs):
        super().__init__(**kwargs)           # cooperative: needed for multiple inheritance
        self.id = person_id
        self.__first_name = ""               # private (name-mangled) attributes (Task 4)
        self.__last_name = ""
        self.__email = ""
        self.first_name = first_name         # go through the validating setters
        self.last_name = last_name
        self.email = email
        Person._people_created += 1

    # ---- encapsulation: @property getters / setters with validation ----
    @property
    def first_name(self):
        return self.__first_name

    @first_name.setter
    def first_name(self, value):
        self.__first_name = self._clean_name(value, "First name")

    @property
    def last_name(self):
        return self.__last_name

    @last_name.setter
    def last_name(self, value):
        self.__last_name = self._clean_name(value, "Last name")

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, value):
        value = (value or "").strip().lower()
        if not Person.is_valid_email(value):
            raise ValueError(f"'{value}' is not a valid email address.")
        self.__email = value

    @property
    def full_name(self):                     # read-only computed property
        return f"{self.first_name} {self.last_name}"

    # ---- static / class methods (Task 2) ----
    @staticmethod
    def is_valid_email(value):
        return bool(Person._EMAIL_PATTERN.match(value or ""))

    @staticmethod
    def _clean_name(value, label):
        value = (value or "").strip()
        if not value:
            raise ValueError(f"{label} is required.")
        return value.title()

    @classmethod
    def people_created(cls):
        return Person._people_created

    # ---- abstract interface: every subclass MUST implement these (Task 6) ----
    @abstractmethod
    def describe_role(self):
        """Return a one-line description of the person's role."""

    @abstractmethod
    def dashboard_summary(self):
        """Return text shown on that person's dashboard card."""

    def __str__(self):
        return f"{self.full_name} <{self.email}>"


class Student(Person):
    """Single inheritance: Student IS-A Person (Task 5)."""

    def __init__(self, *, student_number, programme, year_of_study=1, **kwargs):
        super().__init__(**kwargs)
        self.__student_number = ""
        self.__programme = ""
        self.__year = 1
        self.student_number = student_number
        self.programme = programme
        self.year_of_study = year_of_study

    @property
    def student_number(self):
        return self.__student_number

    @student_number.setter
    def student_number(self, value):
        value = (value or "").strip().upper()
        if not value:
            raise ValueError("Student number is required.")
        self.__student_number = value

    @property
    def programme(self):
        return self.__programme

    @programme.setter
    def programme(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Programme is required.")
        self.__programme = value

    @property
    def year_of_study(self):
        return self.__year

    @year_of_study.setter
    def year_of_study(self, value):
        value = int(value)
        if not 1 <= value <= 6:
            raise ValueError("Year of study must be between 1 and 6.")
        self.__year = value

    # method overriding of abstract methods (polymorphism)
    def describe_role(self):
        return f"Student ({self.student_number}) - {self.programme}, year {self.year_of_study}"

    def dashboard_summary(self):
        return f"{self.full_name}: learning dashboard for {self.programme}"


class Instructor(Person):
    """Hierarchical inheritance: Student and Instructor both extend Person."""

    def __init__(self, *, department, **kwargs):
        super().__init__(**kwargs)
        self.__department = ""
        self.department = department

    @property
    def department(self):
        return self.__department

    @department.setter
    def department(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Department is required.")
        self.__department = value

    def describe_role(self):
        return f"Instructor - {self.department}"

    def dashboard_summary(self):
        return f"{self.full_name}: teaching dashboard for {self.department}"


class TeachingAssistant(Student, Instructor):
    """Multiple inheritance (diamond): a TA is both a Student and an Instructor.

    MRO: TeachingAssistant -> Student -> Instructor -> Person -> ABC -> object
    Because every __init__ uses super() and keyword arguments, Person.__init__
    runs exactly once.
    """

    def describe_role(self):
        return ("Teaching Assistant | " + Student.describe_role(self)
                + " | " + Instructor.describe_role(self))

    def dashboard_summary(self):
        return f"{self.full_name}: combined study + teaching dashboard"
