"""Database operations for book references."""

from sqlalchemy import text

from config import db
from entities.book_reference import Reference


def get_references():
    """Return all references as domain entities."""
    result = db.session.execute(text("""SELECT b.id, b.title, b.author, b.year, t.tag
                                        FROM book_references AS b 
                                        LEFT JOIN reference_tags AS t
                                        ON t.reference_id = b.id"""))
    references = result.fetchall()
    return [Reference(ref[0], ref[1], ref[2], ref[3], ref[4]) for ref in references]


def db_create_reference(title, author, year):
    """Insert a reference and commit the transaction."""
    sql = text("INSERT INTO book_references (title, author, year) VALUES (:title, :author, :year)")
    db.session.execute(sql, { "title": title, "author": author, "year": year })
    reference_id = db.session.execute(text("SELECT last_insert_rowid()")).scalar()
    db.session.commit()
    return reference_id  # Get the ID of the newly created reference


def db_update_book_reference(reference_id, title, author, year):
    """Update a reference and commit the transaction."""
    sql = text(
        "UPDATE book_references SET title = :title, author = :author, "
        "year = :year WHERE id = :id"
    )
    db.session.execute(sql, { "title": title, "author": author, "year": year, "id": reference_id })
    db.session.commit()


def get_reference_by_id(reference_id):
    """Return one reference by ID, or None if it does not exist."""
    sql = text("SELECT id, title, author, year FROM book_references WHERE id = :id")
    result = db.session.execute(sql, { "id": reference_id })
    reference = result.fetchone()
    if reference:
        return Reference(reference[0], reference[1], reference[2], reference[3])
    return None

def db_delete_reference(reference_id):
    """Delete a reference and commit the transaction."""
    sql = text("DELETE FROM book_references WHERE id = :id")
    db.session.execute(sql, { "id": reference_id })
    db.session.commit()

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
