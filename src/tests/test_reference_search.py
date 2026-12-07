"""Integration tests for reference searching and relevance ranking."""

import unittest

from flask import Flask

from config import db
from db_helper import setup_db
from repositories.reference_repository import (
    db_create_reference,
    search_references,
)
from repositories.tag_repository import db_update_reference_tags


class TestReferenceSearch(unittest.TestCase):
    """Verify literal search across types and relevance ordering."""

    @classmethod
    def setUpClass(cls):
        cls.app = Flask(__name__)
        cls.app.config.update(
            SQLALCHEMY_DATABASE_URI="sqlite://",
            SQLALCHEMY_TRACK_MODIFICATIONS=False,
        )
        db.init_app(cls.app)

    def setUp(self):
        self.app_context = self.app.app_context()
        self.app_context.push()
        setup_db()

    def tearDown(self):
        db.session.remove()
        self.app_context.pop()

    @staticmethod
    def create_book(title, author="Someone", year=2020):
        return db_create_reference(
            {"title": title, "author": author, "year": year}
        )

    @staticmethod
    def create_article(title, journal, author="Someone", year=2020):
        return db_create_reference(
            {
                "title": title,
                "author": author,
                "journal": journal,
                "year": year,
                "volume": 1,
                "pages": "1-5",
            },
            "article",
        )

    @staticmethod
    def create_inproceeding(title, booktitle, author="Someone", year=2020):
        return db_create_reference(
            {
                "title": title,
                "author": author,
                "year": year,
                "booktitle": booktitle,
                "pages": None,
            },
            "inproceeding",
        )

    def test_search_matches_symbols_fields_and_tags_across_types(self):
        """Treat punctuation literally and search type-specific fields and tags."""
        self.create_book("Dune 100% Complete")
        article_id = self.create_article("An Article", "Journal + Science")
        proceedings_id = self.create_inproceeding("A Paper", "C++ Proceedings")
        tagged_book_id = self.create_book("A Tagged Book")
        db_update_reference_tags(tagged_book_id, ["#reading"])

        self.assertEqual(
            [reference.title for reference in search_references("100%")],
            ["Dune 100% Complete"],
        )
        self.assertEqual(
            [reference.id for reference in search_references("+")],
            [article_id, proceedings_id],
        )
        self.assertEqual(
            [reference.id for reference in search_references("#reading")],
            [tagged_book_id],
        )

    def test_search_ranks_title_before_author_and_other_fields(self):
        """Order exact, prefix, other title, author, and metadata matches."""
        self.create_article("Metadata result", "A needle journal")
        self.create_book("Author result", author="Needle Author")
        self.create_book("A needle title")
        self.create_book("needle title")
        self.create_book("needle")

        self.assertEqual(
            [reference.title for reference in search_references("NEEDLE")],
            [
                "needle",
                "needle title",
                "A needle title",
                "Author result",
                "Metadata result",
            ],
        )

    def test_search_combines_year_and_tag_filters(self):
        """Only return query matches that also satisfy active filters."""
        matching_id = self.create_book("Needle 100%", year=1965)
        self.create_book("Needle 100% old", year=1937)
        self.create_article("Needle 100% article", "Research Journal", year=2020)
        db_update_reference_tags(matching_id, ["science-fiction"])

        results = search_references(
            "100%",
            from_year=1950,
            to_year=2000,
            tags=["science-fiction"],
        )

        self.assertEqual([reference.id for reference in results], [matching_id])
        self.assertEqual(search_references("no matching reference"), [])


if __name__ == "__main__":
    unittest.main()
