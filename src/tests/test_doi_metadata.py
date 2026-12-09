"""Unit tests for DOI metadata retrieval and mapping."""

import unittest
from unittest.mock import Mock, patch

import requests

from doi_metadata import DOIError, fetch_doi_metadata


class TestDOIMetadata(unittest.TestCase):
    """Verify DOI validation, provider requests, and CSL field mapping."""

    @patch("doi_metadata.requests.get")
    def test_maps_article_metadata_and_accepts_resolver_url(self, get):
        """Map CSL article fields to the existing article form."""
        response = Mock()
        response.json.return_value = {
            "type": "journal-article",
            "title": ["A Research Article"],
            "author": [
                {"given": "Jane", "family": "Doe"},
                {"literal": "John Smith"},
            ],
            "issued": {"date-parts": [[2024, 3, 5]]},
            "container-title": ["Television &amp; New Media"],
            "volume": "12",
            "page": "10-20",
        }
        get.return_value = response

        result = fetch_doi_metadata("https://doi.org/10.1000/example")

        self.assertEqual(
            result,
            {
                "reference_type": "article",
                "title": "A Research Article",
                "author": "Jane Doe and John Smith",
                "year": "2024",
                "journal": "Television & New Media",
                "volume": "12",
                "pages": "10-20",
                "booktitle": "",
            },
        )
        get.assert_called_once_with(
            "https://doi.org/10.1000/example",
            headers={"Accept": "application/vnd.citationstyles.csl+json"},
            timeout=10,
        )

    @patch("doi_metadata.requests.get")
    def test_maps_conference_metadata(self, get):
        """Use the proceedings container title for an inproceedings reference."""
        response = Mock()
        response.json.return_value = {
            "type": "proceedings-article",
            "title": ["Conference Paper"],
            "container-title": ["Proceedings of Testing"],
            "page": "1-8",
        }
        get.return_value = response

        result = fetch_doi_metadata("10.1234/conference.paper")

        self.assertEqual(result["reference_type"], "inproceeding")
        self.assertEqual(result["booktitle"], "Proceedings of Testing")
        self.assertEqual(result["pages"], "1-8")
        self.assertEqual(result["year"], "")

    @patch("doi_metadata.requests.get")
    def test_shortens_long_author_lists_to_fit_existing_field(self, get):
        """Use first-author et al. when all contributors exceed field length."""
        response = Mock()
        response.json.return_value = {
            "type": "journal-article",
            "title": ["Collaborative Research"],
            "author": [
                {"given": f"Researcher{i}", "family": "Example"}
                for i in range(5)
            ],
        }
        get.return_value = response

        result = fetch_doi_metadata("10.1234/long-author-list")

        self.assertEqual(result["author"], "Researcher0 Example et al.")

    @patch("doi_metadata.requests.get")
    def test_reads_published_year_when_issued_date_is_unavailable(self, get):
        """Use other CSL publication dates and ignore malformed date values."""
        response = Mock()
        response.json.return_value = {
            "type": "book",
            "title": ["A Conference Volume"],
            "issued": "Unknown",
            "published": {"date-parts": [[2023]]},
        }
        get.return_value = response

        result = fetch_doi_metadata("10.1234/conference-volume")

        self.assertEqual(result["reference_type"], "book")
        self.assertEqual(result["year"], "2023")

    @patch("doi_metadata.requests.get")
    def test_rejects_invalid_doi_without_request(self, get):
        """Reject malformed identifiers before making an external request."""
        with self.assertRaises(DOIError):
            fetch_doi_metadata("https://example.com/10.1000/not-a-doi")
        get.assert_not_called()

    @patch("doi_metadata.requests.get")
    def test_reports_lookup_failures(self, get):
        """Convert HTTP and network failures to a user-facing DOI error."""
        get.side_effect = requests.Timeout

        with self.assertRaises(DOIError):
            fetch_doi_metadata("10.1000/unavailable")

    @patch("doi_metadata.requests.get")
    def test_requires_a_metadata_title(self, get):
        """Reject a DOI response that cannot identify a reference."""
        response = Mock()
        response.json.return_value = {"author": [{"family": "Doe"}]}
        get.return_value = response

        with self.assertRaises(DOIError):
            fetch_doi_metadata("10.1000/no-title")


if __name__ == "__main__":
    unittest.main()
