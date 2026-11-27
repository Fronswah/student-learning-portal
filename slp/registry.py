"""Task 3: in-memory data structures (dict + list) managing many objects."""


class Registry:
    """Dictionary-backed collection: {id: object}. Provides add/update/delete/display."""

    def __init__(self, label):
        self.label = label
        self._items = {}                      # dict: id -> object

    def add(self, obj):
        if obj.id is None:
            raise ValueError("Object must have an id before it is stored.")
        self._items[obj.id] = obj
        return obj

    def update(self, obj):
        if obj.id not in self._items:
            raise KeyError(f"{self.label} #{obj.id} not found.")
        self._items[obj.id] = obj
        return obj

    def delete(self, obj_id):
        return self._items.pop(obj_id, None)

    def get(self, obj_id):
        return self._items.get(obj_id)

    def clear(self):
        self._items.clear()

    def all(self):
        """Return a list of all objects, ordered by id."""
        return [self._items[key] for key in sorted(self._items)]

    def find(self, predicate):
        return [item for item in self.all() if predicate(item)]

    def display(self):
        lines = [f"--- {self.label} ({len(self)}) ---"]
        lines += [f"#{item.id}: {item}" for item in self.all()]
        return "\n".join(lines)

    def __len__(self):
        return len(self._items)

    def __contains__(self, obj_id):
        return obj_id in self._items
