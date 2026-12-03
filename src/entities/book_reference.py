"""Domain entity representing a reference of any supported type."""


class Reference:
    """Store the fields belonging to a reference and build its URLs."""

    # pylint: disable=too-few-public-methods,too-many-arguments
    # pylint: disable=too-many-positional-arguments
    def __init__(
        self,
        id,
        title,
        author,
        year,
        tag=None,
        reference_type="book",
        tags=None,
        **extra_fields,
    ):
        """Initialize a reference with its database fields."""
        # pylint: disable=redefined-builtin
        self.id = id
        self.title = title
        self.author = author
        self.year = year
        self.tags = list(tags) if tags is not None else ([tag] if tag else [])
        self.tag = ", ".join(self.tags)
        self.reference_type = reference_type
        for field, value in extra_fields.items():
            setattr(self, field, value)

    @property
    def _type_path(self):
        """Return the optional type segment for type-specific URLs."""
        if self.reference_type == "book":
            return ""
        return f"/{self.reference_type}"

    @property
    def reference_url(self):
        """Return the URL of the reference detail page."""
        return f"/reference{self._type_path}/{self.id}"

    @property
    def edit_url(self):
        """Return the URL of the reference edit page."""
        return f"/edit_reference{self._type_path}/{self.id}"

    @property
    def delete_url(self):
        """Return the URL of the reference delete page."""
        return f"/delete_reference{self._type_path}/{self.id}"

    @property
    def bibtex_url(self):
        """Return the URL of the reference BibTeX page."""
        return f"/bibtex{self._type_path}/{self.id}"

    def __str__(self):
        """Return a readable representation of the reference."""
        return f"{self.title} ({self.year}) by {self.author}"
