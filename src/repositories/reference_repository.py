"""Database operations for all supported reference types."""

from sqlalchemy import bindparam, text

from config import db
from entities.book_reference import Reference

REFERENCE_TYPES = {
    "book": {
        "table": "book_references",
        "tag_column": "book_reference_id",
        "columns": ("id", "title", "author", "year"),
        "fields": ("title", "author", "year"),
    },
    "article": {
        "table": "article_references",
        "tag_column": "article_reference_id",
        "columns": (
            "id",
            "title",
            "author",
            "journal",
            "year",
            "volume",
            "pages",
        ),
        "fields": ("title", "author", "journal", "year", "volume", "pages"),
    },
    "inproceeding": {
        "table": "inproceeding_references",
        "tag_column": "inproceeding_reference_id",
        "columns": ("id", "title", "author", "year", "booktitle", "pages"),
        "fields": ("title", "author", "year", "booktitle", "pages"),
    },
}


def get_reference_fields(reference_type):
    """Return the form/database field names for a reference type."""
    return REFERENCE_TYPES[reference_type]["fields"]


def _build_reference(reference_type, row):
    """Create a reference entity from a database row."""
    config = REFERENCE_TYPES[reference_type]
    values = dict(zip(config["columns"], row))
    return Reference(
        values.pop("id"),
        values.pop("title"),
        values.pop("author"),
        values.pop("year"),
        reference_type=reference_type,
        **values,
    )


def _select_sql(reference_type, conditions=None):
    """Build a select statement for a reference type."""
    config = REFERENCE_TYPES[reference_type]
    columns = ", ".join(f"b.{column}" for column in config["columns"])
    where_clause = ""
    if conditions:
        where_clause = " WHERE " + " AND ".join(conditions)
    sql = (
        f"SELECT {columns}, t.name "
        f"FROM {config['table']} AS b "
        "LEFT JOIN reference_tags AS rt "
        f"ON rt.{config['tag_column']} = b.id "
        "LEFT JOIN tags AS t ON t.id = rt.tag_id"
        f"{where_clause} ORDER BY b.id, t.name"
    )
    return text(sql)


def _fetch_references(reference_type, conditions=None, parameters=None):
    """Execute a select and return the matching reference entities."""
    sql = _select_sql(reference_type, conditions)
    if parameters and "tags" in parameters:
        sql = sql.bindparams(bindparam("tags", expanding=True))
    result = db.session.execute(sql, parameters or {})
    references_by_id = {}
    for row in result.fetchall():
        reference_id = row[0]
        if reference_id not in references_by_id:
            reference = _build_reference(reference_type, row[:-1])
            reference.tags = []
            references_by_id[reference_id] = reference
        if row[-1] and row[-1] not in references_by_id[reference_id].tags:
            references_by_id[reference_id].tags.append(row[-1])

    references = list(references_by_id.values())
    for reference in references:
        reference.tag = ", ".join(reference.tags)
    return references


def get_references():
    """Return all references of every type as domain entities."""
    references = []
    for reference_type in REFERENCE_TYPES:
        references.extend(get_references_by_type(reference_type))
    return references


def get_references_by_type(reference_type):
    """Return all references of one supported type."""
    return _fetch_references(reference_type)


def get_tags():
    """Return all tags assigned to references."""
    result = db.session.execute(
        text(
            "SELECT DISTINCT tags.name FROM tags "
            "JOIN reference_tags ON reference_tags.tag_id = tags.id "
            "ORDER BY tags.name"
        )
    )
    return [row[0] for row in result.fetchall()]


# pylint: disable=duplicate-code
def filter_references(from_year=None, to_year=None, tags=None):
    """Return references matching optional year bounds and selected tags."""
    references = []
    for reference_type, config in REFERENCE_TYPES.items():
        conditions = []
        parameters = {}
        if from_year is not None:
            conditions.append("b.year >= :from_year")
            parameters["from_year"] = from_year
        if to_year is not None:
            conditions.append("b.year <= :to_year")
            parameters["to_year"] = to_year
        if tags:
            conditions.append(
                "b.id IN "
                "(SELECT rt."
                f"{config['tag_column']} FROM reference_tags AS rt "
                "JOIN tags AS t ON t.id = rt.tag_id "
                "WHERE t.name IN :tags)"
            )
            parameters["tags"] = tags

        references.extend(
            _fetch_references(reference_type, conditions, parameters)
        )
    return references


def search_references(query, from_year=None, to_year=None, tags=None):
    """Search literal text across reference fields and rank the matches."""
    references = (
        filter_references(from_year, to_year, tags)
        if from_year is not None or to_year is not None or tags
        else get_references()
    )
    search_text = query.casefold()
    ranked_references = []

    for reference in references:
        config = REFERENCE_TYPES[reference.reference_type]
        searchable_values = [
            getattr(reference, field, None) for field in config["fields"]
        ]
        searchable_values.extend(reference.tags)
        if not any(
            value is not None and search_text in str(value).casefold()
            for value in searchable_values
        ):
            continue

        title = reference.title.casefold()
        author = reference.author.casefold()
        if title == search_text:
            relevance = 0
        elif title.startswith(search_text):
            relevance = 1
        elif search_text in title:
            relevance = 2
        elif search_text in author:
            relevance = 3
        else:
            relevance = 4
        ranked_references.append((relevance, reference))

    return [
        reference
        for _, reference in sorted(
            ranked_references,
            key=lambda match: match[0],
        )
    ]


def db_create_reference(data, reference_type="book"):
    """Insert a reference of the given type and return its ID."""
    config = REFERENCE_TYPES[reference_type]
    fields = config["fields"]
    column_list = ", ".join(fields)
    placeholders = ", ".join(f":{field}" for field in fields)
    sql = text(
        f"INSERT INTO {config['table']} ({column_list}) "
        f"VALUES ({placeholders})"
    )
    db.session.execute(sql, {field: data.get(field) for field in fields})
    reference_id = db.session.execute(
        text("SELECT last_insert_rowid()")
    ).scalar()
    db.session.commit()
    return reference_id


def db_update_reference(reference_id, data, reference_type="book"):
    """Update a reference of the given type and commit the transaction."""
    config = REFERENCE_TYPES[reference_type]
    fields = config["fields"]
    assignments = ", ".join(f"{field} = :{field}" for field in fields)
    sql = text(f"UPDATE {config['table']} SET {assignments} WHERE id = :id")
    parameters = {field: data.get(field) for field in fields}
    parameters["id"] = reference_id
    db.session.execute(sql, parameters)
    db.session.commit()


def get_reference_by_id(reference_id, reference_type="book"):
    """Return one reference by ID, or None if it does not exist."""
    config = REFERENCE_TYPES[reference_type]
    columns = ", ".join(config["columns"])
    sql = text(
        f"SELECT {columns} FROM {config['table']} WHERE id = :id"
    )
    result = db.session.execute(sql, {"id": reference_id})
    reference = result.fetchone()
    if reference:
        return _build_reference(reference_type, reference)
    return None


def db_delete_reference(reference_id, reference_type="book"):
    """Delete a reference of the given type and commit the transaction."""
    config = REFERENCE_TYPES[reference_type]
    sql = text(f"DELETE FROM {config['table']} WHERE id = :id")
    db.session.execute(sql, {"id": reference_id})
    db.session.commit()
