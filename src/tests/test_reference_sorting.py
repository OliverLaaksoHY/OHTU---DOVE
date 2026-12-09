"""Unit tests for sorting references in the index view."""

import importlib
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("DATABASE_URL", "sqlite://")

app_module = importlib.import_module("app")
Reference = importlib.import_module("entities.book_reference").Reference


class TestIndexSorting(unittest.TestCase):
    """Verify the index template sorts references by the selected column."""

    def setUp(self):
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()
        self.references = [
            Reference(1, "The Hobbit", "J. R. R. Tolkien", 1937),
            Reference(2, "Dune", "Frank Herbert", 1965),
            Reference(3, "A Study", "jane doe", 2020),
        ]

    def _get(self, url, references=None):
        with patch("app.get_tags", return_value=[]), patch(
            "app.get_references", return_value=references or []
        ):
            return self.client.get(url)

    def _assert_order(self, response, titles):
        body = response.data.decode("utf-8")
        positions = [body.index(title) for title in titles]
        self.assertEqual(positions, sorted(positions))

    def test_sorts_by_author_case_insensitively(self):
        """Sort authors alphabetically regardless of letter case."""
        response = self._get("/?sort=author", self.references)

        self.assertEqual(response.status_code, 200)
        self._assert_order(response, ["Dune", "The Hobbit", "A Study"])

    def test_sorts_by_year_descending(self):
        """Sort years from newest to oldest when descending."""
        response = self._get("/?sort=year&order=desc", self.references)

        self.assertEqual(response.status_code, 200)
        self._assert_order(response, ["A Study", "Dune", "The Hobbit"])

    def test_sorts_by_title_ascending(self):
        """Sort titles alphabetically by default."""
        response = self._get("/?sort=title", self.references)

        self.assertEqual(response.status_code, 200)
        self._assert_order(response, ["A Study", "Dune", "The Hobbit"])

    def test_keeps_repository_order_without_sort_parameter(self):
        """Leave the list unsorted when no column is selected."""
        response = self._get("/", self.references)

        self.assertEqual(response.status_code, 200)
        self._assert_order(response, ["The Hobbit", "Dune", "A Study"])

    def test_selected_column_offers_toggle_link(self):
        """Link the active column to the opposite sort direction."""
        response = self._get("/?sort=author&order=asc", self.references)

        self.assertIn(b"sort=author", response.data)
        self.assertIn(b"order=desc", response.data)

    def test_sorts_filtered_references(self):
        """Sort the list returned by the active filters."""
        references = [self.references[0], self.references[1]]
        with patch("app.get_tags", return_value=["science-fiction"]), patch(
            "app.filter_references", return_value=references
        ):
            response = self.client.get(
                "/?tags=science-fiction&sort=year&order=desc"
            )

        self.assertEqual(response.status_code, 200)
        self._assert_order(response, ["Dune", "The Hobbit"])

    def test_unknown_sort_field_returns_bad_request(self):
        """Reject sorting by a field that does not exist."""
        response = self.client.get("/?sort=unknown")

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
