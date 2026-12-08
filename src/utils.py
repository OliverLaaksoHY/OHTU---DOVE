"""Validation helpers for reference form input."""

import re


class UserInputError(Exception):
    """Raised when user-provided reference data is invalid."""


def validate_text_entries(entries: list):
    """Validate that text fields are non-empty and no longer than 50 characters."""
    # entries is a list of tuples where each tuple is (variable_name, variable_value)
    for entry_name, entry_value in entries:
        if not entry_value:
            raise UserInputError(f"{entry_name} must be at least 1 letter")
        max_length = 100 if entry_name == "title" else 50
        if len(entry_value) > max_length:
            if entry_name == "title":
                raise UserInputError(
                    "title must be no longer than 100 characters"
                )
            raise UserInputError(f"{entry_name} must be under 50 characters long")


def validate_year_entry(year):
    """Validate that a year is a four-digit value between 1000 and 2999."""
    if not re.search("^[1-2][0-9]{3}$", year):
        raise UserInputError("Year must be an integer between 1000 and 2999")


def validate_volume_entry(volume):
    """Validate that a volume is a positive integer."""
    if not re.search("^[1-9][0-9]*$", volume):
        raise UserInputError("Volume must be a positive integer")


def validate_tag(tag):
    """Validate and normalize a tag."""
    tag = tag.strip()

    if len(tag) > 50:
        raise UserInputError("Tag is too long")

    return tag
