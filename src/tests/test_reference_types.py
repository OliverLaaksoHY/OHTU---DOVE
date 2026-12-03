"""Unit tests for article and inproceedings references."""

import unittest

from bibtex import to_bibtex
from entities.book_reference import Reference
from utils import UserInputError, validate_volume_entry


class TestReferenceTypes(unittest.TestCase):
    """Verify type-aware URLs, BibTeX output, and validation."""

    def test_book_uses_legacy_urls(self):
        """Keep the original book URLs unchanged."""
        reference = Reference(1, "The Hobbit", "J. R. R. Tolkien", 1937)
        self.assertEqual(reference.reference_url, "/reference/1")
        self.assertEqual(reference.edit_url, "/edit_reference/1")

    def test_typed_references_include_type_in_urls(self):
        """Include the reference type in article and inproceedings URLs."""
        reference = Reference(
            2, "An Article", "Jane Doe", 2020, reference_type="article"
        )
        self.assertEqual(reference.reference_url, "/reference/article/2")
        self.assertEqual(reference.bibtex_url, "/bibtex/article/2")

    def test_formats_an_article_entry(self):
        """Format an article as a complete BibTeX article entry."""
        reference = Reference(
            1,
            "An Article",
            "Jane Doe",
            2020,
            reference_type="article",
            journal="A Journal",
            volume=5,
            pages="10--20",
        )
        expected = (
            "@article{doe2020,\n"
            "  title = {An Article},\n"
            "  author = {Jane Doe},\n"
            "  journal = {A Journal},\n"
            "  year = {2020},\n"
            "  volume = {5},\n"
            "  pages = {10--20}\n"
            "}\n"
        )

        self.assertEqual(to_bibtex(reference), expected)

    def test_formats_an_inproceedings_entry_with_pages(self):
        """Format an inproceedings reference including optional pages."""
        reference = Reference(
            1,
            "A Paper",
            "Jane Doe",
            2021,
            reference_type="inproceeding",
            booktitle="Proceedings",
            pages="1--9",
        )
        expected = (
            "@inproceedings{doe2021,\n"
            "  title = {A Paper},\n"
            "  author = {Jane Doe},\n"
            "  booktitle = {Proceedings},\n"
            "  pages = {1--9},\n"
            "  year = {2021}\n"
            "}\n"
        )

        self.assertEqual(to_bibtex(reference), expected)

    def test_formats_an_inproceedings_entry_without_pages(self):
        """Omit the pages field when it is not set."""
        reference = Reference(
            1,
            "A Paper",
            "Jane Doe",
            2021,
            reference_type="inproceeding",
            booktitle="Proceedings",
            pages=None,
        )
        expected = (
            "@inproceedings{doe2021,\n"
            "  title = {A Paper},\n"
            "  author = {Jane Doe},\n"
            "  booktitle = {Proceedings},\n"
            "  year = {2021}\n"
            "}\n"
        )

        self.assertEqual(to_bibtex(reference), expected)

    def test_accepts_positive_volume(self):
        """Accept a positive integer volume."""
        validate_volume_entry("1")
        validate_volume_entry("42")

    def test_rejects_invalid_volume(self):
        """Reject empty, zero, negative, and non-numeric volumes."""
        for volume in ("", "0", "-1", "abc"):
            with self.subTest(volume=volume):
                with self.assertRaises(UserInputError):
                    validate_volume_entry(volume)


if __name__ == "__main__":
    unittest.main()
