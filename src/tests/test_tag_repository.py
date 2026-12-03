"""Integration tests for normalized tags across reference types."""

import unittest

from flask import Flask
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from config import db
from db_helper import reset_db, setup_db
from repositories.reference_repository import (
    db_create_reference,
    db_delete_reference,
    filter_references,
    get_references,
    get_tags,
)
from repositories.tag_repository import (
    db_add_tag_to_reference,
    db_update_reference_tags,
    get_reference_tag,
)


class TestTagRepository(unittest.TestCase):
    """Verify tag persistence, sharing, filtering, and migration."""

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
        reset_db()

    def tearDown(self):
        db.session.remove()
        self.app_context.pop()

    def test_tags_are_shared_and_filter_all_reference_types(self):
        """A reference can have many tags, and tags can be shared across types."""
        book_id = db_create_reference(
            {"title": "A Book", "author": "An Author", "year": 2020}
        )
        article_id = db_create_reference(
            {
                "title": "An Article",
                "author": "An Author",
                "journal": "A Journal",
                "year": 2021,
                "volume": 1,
                "pages": "1-5",
            },
            "article",
        )
        proceedings_id = db_create_reference(
            {
                "title": "A Paper",
                "author": "An Author",
                "year": 2022,
                "booktitle": "Proceedings",
                "pages": "1-5",
            },
            "inproceeding",
        )
        db_update_reference_tags(
            book_id, ["shared", "book-only", "shared"], "book"
        )
        db_update_reference_tags(
            article_id, ["shared", "article-only"], "article"
        )
        db_update_reference_tags(
            proceedings_id, ["shared"], "inproceeding"
        )

        self.assertEqual(get_reference_tag(book_id), ["book-only", "shared"])
        self.assertEqual(
            get_reference_tag(article_id, "article"),
            ["article-only", "shared"],
        )
        self.assertEqual(get_tags(), ["article-only", "book-only", "shared"])
        self.assertEqual(
            {reference.reference_type for reference in filter_references(tags=["shared"])},
            {"book", "article", "inproceeding"},
        )
        self.assertEqual(len(get_references()), 3)

        db_delete_reference(book_id)
        self.assertEqual(get_tags(), ["article-only", "shared"])
        self.assertEqual(get_reference_tag(article_id, "article"), ["article-only", "shared"])
        db_delete_reference(article_id, "article")
        self.assertEqual(get_tags(), ["shared"])
        db_delete_reference(proceedings_id, "inproceeding")
        self.assertEqual(get_tags(), [])

    def test_database_enforces_unique_tags_links_and_foreign_keys(self):
        """The schema rejects duplicate names, duplicate links, and orphan links."""
        book_id = db_create_reference(
            {"title": "A Book", "author": "An Author", "year": 2020}
        )
        db_add_tag_to_reference(book_id, "shared")

        with self.assertRaises(IntegrityError):
            db.session.execute(
                text("INSERT INTO tags (name) VALUES ('shared')")
            )
        db.session.rollback()

        tag_id = db.session.execute(
            text("SELECT id FROM tags WHERE name = 'shared'")
        ).scalar_one()
        with self.assertRaises(IntegrityError):
            db.session.execute(
                text(
                    "INSERT INTO reference_tags (book_reference_id, tag_id) "
                    "VALUES (:reference_id, :tag_id)"
                ),
                {"reference_id": book_id, "tag_id": tag_id},
            )
        db.session.rollback()

        with self.assertRaises(IntegrityError):
            db.session.execute(
                text(
                    "INSERT INTO reference_tags (book_reference_id, tag_id) "
                    "VALUES (999999, :tag_id)"
                ),
                {"tag_id": tag_id},
            )
        db.session.rollback()

    def test_setup_recreates_the_normalized_tag_schema(self):
        """Setup clears existing records and recreates the normalized schema."""
        book_id = db_create_reference(
            {"title": "A Book", "author": "An Author", "year": 2020}
        )
        db_add_tag_to_reference(book_id, "legacy")

        setup_db()

        self.assertEqual(get_reference_tag(book_id), [])
        self.assertEqual(get_tags(), [])
        self.assertEqual(get_references(), [])


if __name__ == "__main__":
    unittest.main()
