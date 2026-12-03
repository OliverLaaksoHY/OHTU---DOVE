"""Compatibility wrappers for book-reference database operations."""

from repositories import reference_repository


def get_references():
    """Return all book references as domain entities."""
    return reference_repository.get_references_by_type("book")


def get_tags():
    """Return all tags assigned to references."""
    return reference_repository.get_tags()


def filter_references(from_year=None, to_year=None, tags=None):
    """Return matching book references."""
    return [
        reference
        for reference in reference_repository.filter_references(
            from_year, to_year, tags
        )
        if reference.reference_type == "book"
    ]


def db_create_reference(title, author, year):
    """Insert a book reference and return its ID."""
    return reference_repository.db_create_reference(
        {"title": title, "author": author, "year": year}
    )


def db_update_book_reference(reference_id, title, author, year):
    """Update a book reference."""
    reference_repository.db_update_reference(
        reference_id,
        {"title": title, "author": author, "year": year},
    )


def get_reference_by_id(reference_id):
    """Return one book reference by ID, or None if it does not exist."""
    return reference_repository.get_reference_by_id(reference_id)


def db_delete_reference(reference_id):
    """Delete a book reference and its tag associations."""
    reference_repository.db_delete_reference(reference_id)
