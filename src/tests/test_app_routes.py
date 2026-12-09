"""Focused tests for reference application routes."""

import importlib
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("DATABASE_URL", "sqlite://")

app_module = importlib.import_module("app")


class TestAppRoutes(unittest.TestCase):
    """Cover route behavior not exercised by repository-level tests."""

    def setUp(self):
        app_module.app.config["TESTING"] = True
        app_module.app.secret_key = "test-secret"
        self.client = app_module.app.test_client()

    @patch("app.get_tags", return_value=[])
    @patch("app.search_references", return_value=[])
    def test_index_search_and_rejects_invalid_year_ranges(
        self, search_references, _get_tags
    ):
        """Test the index route's search functionality and its handling of invalid year ranges."""
        response = self.client.get(
            "/?search=Dune&from_year=2000&to_year=2020&tags=fiction"
        )

        self.assertEqual(response.status_code, 200)
        search_references.assert_called_once_with(
            "Dune", 2000, 2020, ["fiction"]
        )
        for query in ("from_year=abc", "from_year=2020&to_year=2000"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(f"/?{query}").status_code, 400)

    def test_add_reference_routes_default_and_select_type(self):
        """Test that the add_reference route defaults to 'book' type 
        and correctly redirects when a specific type is selected."""
        response = self.client.get("/add_reference?type=unknown")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'<option value="book" selected>', response.data)

        response = self.client.get("/add_reference/article")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/add_reference?type=article")

    @patch("app.render_template", return_value="rendered")
    @patch("app.to_bibtex", return_value="@article{doe2024}")
    @patch("app.get_reference_tag", return_value=["research"])
    @patch("app.get_reference_by_id")
    def test_typed_reference_pages_render_and_handle_missing_references(
        self, get_reference_by_id, _get_tags, to_bibtex, render_template
    ):
        """Test that typed reference pages render correctly and handle missing references."""
        reference = SimpleNamespace(reference_type="article")
        get_reference_by_id.return_value = reference

        for path in (
            "/reference/article/7",
            "/bibtex/article/7",
            "/edit_reference/article/7",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data, b"rendered")

        to_bibtex.assert_called_once_with(reference)
        get_reference_by_id.return_value = None
        self.assertEqual(self.client.get("/reference/999").status_code, 404)
        self.assertEqual(self.client.get("/reference/unknown/7").status_code, 404)
        render_template.assert_called()

    @patch("app.db_update_reference_tags")
    @patch("app.db_create_reference", return_value=7)
    def test_create_reference_saves_fields_and_deduplicated_tags(
        self, create_reference, update_tags
    ):
        """Test that creating a reference saves the correct fields and deduplicates tags."""
        response = self.client.post(
            "/create_reference",
            data={
                "reference_type": "book",
                "title": "Dune",
                "author": "Frank Herbert",
                "year": "1965",
                "tags": "fiction, science-fiction, fiction",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/")
        create_reference.assert_called_once_with(
            {"title": "Dune", "author": "Frank Herbert", "year": "1965"},
            "book",
        )
        update_tags.assert_called_once_with(7, ["fiction", "science-fiction"], "book")

    @patch("app.db_update_reference_tags")
    @patch("app.db_update_reference")
    def test_update_inproceeding_allows_empty_optional_pages(
        self, update_reference, update_tags
    ):
        """Test that updating an inproceeding reference allows empty optional pages field."""
        response = self.client.post(
            "/update_reference",
            data={
                "reference_type": "inproceeding",
                "reference_id": "12",
                "title": "A Paper",
                "author": "Jane Doe",
                "year": "2024",
                "booktitle": "Proceedings",
                "pages": "",
                "tags": "conference",
            },
        )

        self.assertEqual(response.status_code, 302)
        update_reference.assert_called_once_with(
            "12",
            {
                "title": "A Paper",
                "author": "Jane Doe",
                "year": "2024",
                "booktitle": "Proceedings",
                "pages": None,
            },
            "inproceeding",
        )
        update_tags.assert_called_once_with("12", ["conference"], "inproceeding")

    @patch("app.get_reference_by_id")
    def test_typed_delete_cancel_returns_to_reference(self, get_reference_by_id):
        """Test that canceling a delete operation redirects back to the reference page."""
        get_reference_by_id.return_value = SimpleNamespace(
            reference_url="/reference/article/7"
        )

        response = self.client.post(
            "/delete_reference/article/7",
            data={"cancel": "Cancel"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/reference/article/7")


if __name__ == "__main__":
    unittest.main()
