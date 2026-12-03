"""Database operations for reference tags."""

from sqlalchemy import text

from config import db
from repositories.reference_repository import REFERENCE_TYPES


def _insert_tag_link(reference_id, tag, reference_type):
    """Insert a normalized tag and associate it with the requested reference."""
    tag_column = REFERENCE_TYPES[reference_type]["tag_column"]
    db.session.execute(
        text("INSERT OR IGNORE INTO tags (name) VALUES (:name)"),
        {"name": tag},
    )
    tag_id = db.session.execute(
        text("SELECT id FROM tags WHERE name = :name"),
        {"name": tag},
    ).scalar_one()
    db.session.execute(
        text(
            "INSERT OR IGNORE INTO reference_tags "
            f"({tag_column}, tag_id) VALUES (:reference_id, :tag_id)"
        ),
        {"reference_id": reference_id, "tag_id": tag_id},
    )


def db_add_tag_to_reference(reference_id, tag, reference_type="book"):
    """Add one tag to a reference and commit the transaction."""
    _insert_tag_link(reference_id, tag, reference_type)
    db.session.commit()


def get_reference_tag(reference_id, reference_type="book"):
    """Return the names of all tags assigned to a reference."""
    tag_column = REFERENCE_TYPES[reference_type]["tag_column"]
    result = db.session.execute(
        text(
            "SELECT tags.name FROM reference_tags "
            "JOIN tags ON tags.id = reference_tags.tag_id "
            f"WHERE reference_tags.{tag_column} = :reference_id "
            "ORDER BY tags.name"
        ),
        {"reference_id": reference_id},
    )
    return [row[0] for row in result.fetchall()]


def db_update_reference_tags(reference_id, tags, reference_type="book"):
    """Replace a reference's tag associations and commit the transaction."""
    tag_column = REFERENCE_TYPES[reference_type]["tag_column"]
    db.session.execute(
        text(f"DELETE FROM reference_tags WHERE {tag_column} = :reference_id"),
        {"reference_id": reference_id},
    )
    for tag in tags:
        _insert_tag_link(reference_id, tag, reference_type)
    db.session.commit()
