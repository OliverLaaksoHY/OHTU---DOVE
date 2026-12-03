"""Database operations for reference tags."""

from sqlalchemy import text
from config import db

def db_add_tag_to_reference(reference_id, tag):
    """Add a tag to a reference and commit the transction."""
    sql = text("INSERT INTO reference_tags (reference_id, tag) VALUES (:reference_id, :tag)")
    db.session.execute(sql, { "reference_id": reference_id, "tag": tag })
    db.session.commit()

def get_reference_tag(reference_id):
    """Return the tags for a specific reference."""
    sql = text("SELECT tag FROM reference_tags WHERE reference_id = :reference_id")
    result = db.session.execute(sql, { "reference_id": reference_id })
    tags = result.fetchall()
    return [tag[0] for tag in tags] if tags else None

def db_update_reference_tag(reference_id, tag):
    """Update the tag for a reference and commit the transaction."""
    sql = text("UPDATE reference_tags SET tag = :tag WHERE reference_id = :reference_id")
    db.session.execute(sql, { "tag": tag, "reference_id": reference_id })
    db.session.commit()
