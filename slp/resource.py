"""Task 6: abstract LearningResource with polymorphic subclasses."""
from abc import ABC, abstractmethod


class LearningResource(ABC):
    """Abstract base: each subclass defines its own kind, size unit and time."""

    def __init__(self, *, course_id, title, size_value, link="", resource_id=None):
        self.id = resource_id
        self.course_id = int(course_id)
        self.__title = ""
        self.__size = 1
        self.link = link or ""
        self.title = title
        self.size_value = size_value

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        value = (value or "").strip()
        if not value:
            raise ValueError("Resource title is required.")
        self.__title = value

    @property
    def size_value(self):
        return self.__size

    @size_value.setter
    def size_value(self, value):
        value = int(value)
        if value <= 0:
            raise ValueError("Size must be a positive number.")
        self.__size = value

    @property
    @abstractmethod
    def kind(self):
        """'video', 'document' or 'quiz' (stored in the database)."""

    @abstractmethod
    def estimated_minutes(self):
        """Minutes a learner should set aside."""

    @abstractmethod
    def summary(self):
        """Human readable one-liner."""

    # Factory: choose the right subclass from a database 'kind' value
    @classmethod
    def create(cls, kind, **kwargs):
        registry = {"video": VideoResource, "document": DocumentResource, "quiz": QuizResource}
        if kind not in registry:
            raise ValueError(f"Unknown resource kind '{kind}'.")
        return registry[kind](**kwargs)


class VideoResource(LearningResource):
    kind = "video"

    def estimated_minutes(self):
        return self.size_value

    def summary(self):
        return f"Video '{self.title}' - {self.size_value} min"


class DocumentResource(LearningResource):
    kind = "document"
    MINUTES_PER_PAGE = 2

    def estimated_minutes(self):
        return self.size_value * self.MINUTES_PER_PAGE

    def summary(self):
        return f"Document '{self.title}' - {self.size_value} pages"


class QuizResource(LearningResource):
    kind = "quiz"
    MINUTES_PER_QUESTION = 1.5

    def estimated_minutes(self):
        return round(self.size_value * self.MINUTES_PER_QUESTION)

    def summary(self):
        return f"Quiz '{self.title}' - {self.size_value} questions"
