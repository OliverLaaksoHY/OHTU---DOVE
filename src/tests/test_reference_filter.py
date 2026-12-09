"""Unit tests for reference filtering."""

import importlib
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from entities.book_reference import Reference

os.environ.setdefault("DATABASE_URL", "sqlite://")

app_module = importlib.import_module("app")


class TestReferenceFilter(unittest.TestCase):
    """Verify filter options are passed to and rendered by the index route."""

    def setUp(self):
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()

    @patch("app.get_references", return_value=[])
    @patch("app.get_tags", return_value=["science-fiction"])
    def test_index_displays_available_tags(self, _get_tags, _get_references):
        """Show tags provided by the repository in the filter popover."""
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="science-fiction"', response.data)

    @patch("app.filter_references", return_value=[])
    @patch("app.get_tags", return_value=["science-fiction"])
    def test_index_filters_by_selected_tag(self, _get_tags, filter_references):
        """Pass the selected tag to the repository and keep it checked."""
        response = self.client.get("/?tags=science-fiction")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="science-fiction"', response.data)
        self.assertIn(b"checked", response.data)
        filter_references.assert_called_once_with(
            None,
            None,
            ["science-fiction"],
        )

    @patch("app.get_references")
    @patch("app.get_tags", return_value=[])
    def test_index_truncates_long_titles_without_losing_full_title(
        self, _get_tags, get_references
    ):
        """Show up to 50 title characters in the list and retain the full title."""
        long_title = "L" * 51
        get_references.return_value = [
            SimpleNamespace(
                title=long_title,
                reference_url="/reference/1",
                author="Jane Doe",
                tag="",
                year=2024,
            ),
            SimpleNamespace(
                title="S" * 50,
                reference_url="/reference/2",
                author="John Doe",
                tag="",
                year=2023,
            ),
        ]

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(f'title="{long_title}"'.encode(), response.data)
        self.assertIn(f'{"L" * 50}...'.encode(), response.data)
        self.assertNotIn(f'{"S" * 50}...'.encode(), response.data)

    @patch("app.filter_references")
    @patch("app.get_tags", return_value=["science-fiction", "fantasy"])
    def test_index_exports_bibtex_for_filtered_references(
        self, _get_tags, filter_references
    ):
        """The BibTeX copy button only exports references matching the tags."""
        filter_references.return_value = [
            Reference(1, "Dune", "Frank Herbert", 1965),
        ]

        response = self.client.get("/?tags=science-fiction")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'class="copy-bibtex"', response.data)
        self.assertIn(b"@book{herbert1965", response.data)
        self.assertNotIn(b"tolkien1937", response.data)

    @patch("app.get_references")
    @patch("app.get_tags", return_value=[])
    def test_index_exports_all_bibtex_without_filters(
        self, _get_tags, get_references
    ):
        """Without filters the copy button exports every reference."""
        get_references.return_value = [
            Reference(1, "Dune", "Frank Herbert", 1965),
            Reference(2, "The Hobbit", "J. R. R. Tolkien", 1937),
        ]

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"@book{herbert1965", response.data)
        self.assertIn(b"@book{tolkien1937", response.data)
