"""Tests for the DOI lookup route."""

import importlib
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("DATABASE_URL", "sqlite://")

app_module = importlib.import_module("app")


class TestDOIRoute(unittest.TestCase):
    """Verify DOI lookup submits, renders, and reports errors correctly."""

    def setUp(self):
        app_module.app.config["TESTING"] = True
        app_module.app.secret_key = "test-secret"
        self.client = app_module.app.test_client()

    @patch(
        "app.fetch_doi_metadata",
        return_value={
            "reference_type": "article",
            "title": "A Research Article",
            "author": "Jane Doe",
            "year": "2024",
            "journal": "Research Journal",
            "volume": "12",
            "pages": "10-20",
            "booktitle": "",
        },
    )
    def test_prefills_article_fields_in_add_form(self, fetch_metadata):
        """Display metadata values in the form for the inferred reference type."""
        response = self.client.post(
            "/search_doi",
            data={"doi": "10.1000/example"},
        )

        self.assertEqual(response.status_code, 200)
        fetch_metadata.assert_called_once_with("10.1000/example")
        self.assertIn(b'<option value="article" selected>', response.data)
        for field_value in (
            b'value="A Research Article"',
            b'value="Jane Doe"',
            b'value="2024"',
            b'value="Research Journal"',
            b'value="12"',
            b'value="10-20"',
        ):
            with self.subTest(field=field_value):
                self.assertIn(field_value, response.data)

    @patch(
        "app.fetch_doi_metadata",
        side_effect=app_module.DOIError("Lookup failed."),
    )
    def test_redirects_and_flashes_when_lookup_fails(self, _fetch_metadata):
        """Return to the add form with a message when lookup fails."""
        response = self.client.post("/search_doi", data={"doi": "invalid"})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/add_reference")

        add_form = self.client.get(response.headers["Location"])
        self.assertEqual(add_form.status_code, 200)
        self.assertIn(b"Lookup failed.", add_form.data)

    def test_create_validation_error_keeps_submitted_form_values(self):
        """Keep imported metadata available for correction after validation."""
        response = self.client.post(
            "/create_reference",
            data={
                "reference_type": "book",
                "title": "Fetched title",
                "author": "Jane Doe",
                "year": "999",
                "tags": "research",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Year must be an integer between 1000 and 2999",
            response.data,
        )
        self.assertIn(b'value="Fetched title"', response.data)
        self.assertIn(b'value="Jane Doe"', response.data)
        self.assertIn(b'value="999"', response.data)
        self.assertIn(b'value="research"', response.data)


if __name__ == "__main__":
    unittest.main()
