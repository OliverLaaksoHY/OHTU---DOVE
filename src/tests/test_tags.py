"""Unit tests for tag validation."""

import unittest

from utils import UserInputError, validate_tag


class TestTagValidation(unittest.TestCase):
    """Verify valid and invalid tag values."""

    def test_accepts_empty_tag(self):
        """Accept an empty tag."""
        self.assertEqual(validate_tag(""), "")

    def test_handles_whitespace_only_tag(self):
        """Treat whitespace-only tags as empty."""
        self.assertEqual(validate_tag("   "), "")

    def test_rejects_too_long_tag(self):
        """Reject tags longer than 50 characters."""
        with self.assertRaises(UserInputError):
            validate_tag("a" * 51)

    def test_removes_surrounding_whitespace(self):
        """Remove whitespace around a tag."""
        self.assertEqual(validate_tag("  Python  "), "Python")
