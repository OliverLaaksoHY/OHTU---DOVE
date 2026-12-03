"""Domain entity representing a book reference."""


class Reference:
    """Store the fields belonging to a book reference."""

    def __init__(self, reference_id, title, author, year, tag = None):
        """Initialize a reference with its database fields."""
        self.id = reference_id
        self.title = title
        self.author = author
        self.year = year
        self.tag = tag

    def __str__(self):
        """Return a readable representation of the reference."""
        return f"{self.title} ({self.year}) by {self.author}"
