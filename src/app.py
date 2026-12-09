"""Flask routes for managing references."""

import json

from flask import abort, flash, jsonify, redirect, render_template, request

import utils
from bibtex import to_bibtex
from config import app, test_env
from doi_metadata import DOIError, fetch_doi_metadata
from db_helper import reset_db
from repositories.reference_repository import (
    REFERENCE_TYPES,
    db_create_reference,
    db_update_reference,
    get_reference_by_id,
    get_reference_fields,
    get_references,
    db_delete_reference,
    filter_references,
    get_tags,
    search_references,
)
from repositories.tag_repository import (
    get_reference_tag,
    db_update_reference_tags,
)
from utils import UserInputError


def _validate_reference_type(reference_type):
    """Abort with 404 when the reference type is unknown."""
    if reference_type not in REFERENCE_TYPES:
        abort(404)


def _collect_reference_data(reference_type):
    """Read and strip the fields belonging to a reference type."""
    data = {}
    for field in get_reference_fields(reference_type):
        value = request.form.get(field, "").strip()
        if reference_type == "inproceeding" and field == "pages" and not value:
            value = None
        data[field] = value
    return data


def _validate_reference_data(reference_type, data):
    """Validate all user-provided fields for a reference type."""
    text_entries = [("title", data["title"]), ("author", data["author"])]
    if reference_type == "article":
        text_entries.extend(
            [("journal", data["journal"]), ("pages", data["pages"])]
        )
        utils.validate_volume_entry(data["volume"])
    elif reference_type == "inproceeding":
        text_entries.append(("booktitle", data["booktitle"]))
        if data["pages"]:
            utils.validate_text_entries([("pages", data["pages"])])
    utils.validate_text_entries(text_entries)
    utils.validate_year_entry(data["year"])


def _type_path(reference_type):
    """Return the URL path segment for a reference type."""
    if reference_type == "book":
        return ""
    return f"/{reference_type}"


def _get_reference(reference_id, reference_type):
    """Fetch a reference using the matching repository signature."""
    if reference_type == "book":
        return get_reference_by_id(reference_id)
    return get_reference_by_id(reference_id, reference_type)


def _remove_reference(reference_id, reference_type):
    """Delete a reference using the matching repository signature."""
    if reference_type == "book":
        db_delete_reference(reference_id)
    else:
        db_delete_reference(reference_id, reference_type)


def _collect_tags():
    """Validate comma-separated tags submitted for any reference type."""
    submitted_tags = request.form.getlist("tags")
    if not submitted_tags:
        submitted_tags = [request.form.get("tag", "")]

    tags = []
    for submitted_tag in submitted_tags:
        for value in submitted_tag.split(","):
            tag = utils.validate_tag(value)
            if tag and tag not in tags:
                tags.append(tag)
    return tags


def _get_reference_tags(reference_id, reference_type):
    """Return the tags assigned to a reference of any type."""
    return get_reference_tag(reference_id, reference_type)


def _create_reference(reference_type):
    """Validate and store a submitted reference."""
    _validate_reference_type(reference_type)
    data = _collect_reference_data(reference_type)
    try:
        tags = _collect_tags()
        _validate_reference_data(reference_type, data)
        reference_id = db_create_reference(data, reference_type)
        db_update_reference_tags(reference_id, tags, reference_type)
    except UserInputError as error:
        flash(str(error))
        return render_template(
            "add_reference.html",
            reference_type=reference_type,
            form_data={**data, "tags": request.form.get("tags", "")},
        )

    return redirect("/")


def _update_reference(reference_type):
    """Validate and update a submitted reference."""
    _validate_reference_type(reference_type)
    data = _collect_reference_data(reference_type)
    reference_id = request.form["reference_id"]
    try:
        tags = _collect_tags()
        _validate_reference_data(reference_type, data)
        db_update_reference(reference_id, data, reference_type)
        db_update_reference_tags(reference_id, tags, reference_type)
    except UserInputError as error:
        flash(str(error))
        return redirect(
            f"/edit_reference{_type_path(reference_type)}/{reference_id}"
        )

    return redirect("/")


def _show_reference(reference_type, reference_id):
    """Render the detail page for one reference."""
    _validate_reference_type(reference_type)
    reference = _get_reference(reference_id, reference_type)
    if not reference:
        return "Reference not found", 404
    tags = _get_reference_tags(reference_id, reference_type)
    return render_template("show_reference.html", reference=reference, tags=tags)


def _bibtex_entry(reference_type, reference_id):
    """Render the BibTeX entry for one reference."""
    _validate_reference_type(reference_type)
    reference = _get_reference(reference_id, reference_type)
    if not reference:
        return "Reference not found", 404
    bibtex = to_bibtex(reference)
    return render_template(
        "bibtex_entry.html",
        reference=reference,
        bibtex=bibtex,
        bibtex_json=json.dumps(bibtex),
    )


def _edit_reference(reference_type, reference_id):
    """Render the edit form for one reference."""
    _validate_reference_type(reference_type)
    reference = _get_reference(reference_id, reference_type)
    if not reference:
        return "Reference not found", 404
    tags = _get_reference_tags(reference_id, reference_type)
    return render_template(
        "edit_reference.html",
        reference=reference,
        reference_type=reference_type,
        tags=tags,
    )


def _delete_reference(reference_type, reference_id):
    """Render the delete confirmation page or delete a reference."""
    _validate_reference_type(reference_type)
    reference = _get_reference(reference_id, reference_type)
    if not reference:
        return "Reference not found", 404

    if request.method == "GET":
        return render_template("delete_reference.html", reference=reference)
    if request.method == "POST" and "delete" in request.form:
        _remove_reference(reference_id, reference_type)
        return redirect("/")

    if reference_type == "book":
        return redirect(f"/reference/{reference_id}")
    return redirect(reference.reference_url)


@app.route("/")
def index():
    """Render references matching the search and selected filters."""
    search_query = request.args.get("search", "").strip()
    from_year = request.args.get("from_year", "").strip()
    to_year = request.args.get("to_year", "").strip()
    sort_by = request.args.get("sort", "").strip()
    sort_order = request.args.get("order", "asc").strip().lower()
    if sort_by not in ("", "title", "author", "tag", "year"):
        abort(400, description="Unknown sort field.")
    try:
        if from_year:
            utils.validate_year_entry(from_year)
        if to_year:
            utils.validate_year_entry(to_year)
    except UserInputError as error:
        abort(400, description=str(error))

    from_year_value = int(from_year) if from_year else None
    to_year_value = int(to_year) if to_year else None
    if (
        from_year_value is not None
        and to_year_value is not None
        and from_year_value > to_year_value
    ):
        abort(400, description="The starting year must not be later than the ending year.")

    available_tags = get_tags()
    selected_tags = [
        tag.strip() for tag in request.args.getlist("tags") if tag.strip()
    ]
    if search_query:
        references = search_references(
            search_query,
            from_year_value,
            to_year_value,
            selected_tags,
        )
    elif from_year_value is not None or to_year_value is not None or selected_tags:
        references = filter_references(
            from_year_value,
            to_year_value,
            selected_tags,
        )
    else:
        references = get_references()
    for reference in references:
        reference.bibtex = to_bibtex(reference)
    return render_template(
        "index.html",
        references=references,
        available_tags=available_tags,
        selected_tags=selected_tags,
        search_query=search_query,
        from_year=from_year,
        to_year=to_year,
        sort_by=sort_by,
        sort_order=sort_order,
        has_active_search_or_filters=bool(
            search_query or from_year or to_year or selected_tags
        ),
    )

@app.route("/add_reference")
def add_reference():
    """Render the form for adding a reference of any type."""
    reference_type = request.args.get("type", "book")
    if reference_type not in REFERENCE_TYPES:
        reference_type = "book"
    return render_template(
        "add_reference.html",
        reference_type=reference_type,
        form_data={},
    )

@app.route("/search_doi", methods=["POST"])
def search_doi():
    """Fetch DOI metadata and show the populated add-reference form."""
    doi = request.form.get("doi", "")
    try:
        form_data = fetch_doi_metadata(doi)
    except DOIError as error:
        flash(str(error))
        return redirect("/add_reference")

    reference_type = form_data.pop("reference_type")
    return render_template(
        "add_reference.html",
        reference_type=reference_type,
        form_data=form_data,
    )

@app.route("/add_reference/<reference_type>")
def add_reference_type(reference_type):
    """Redirect to the unified add reference form with a preselected type."""
    _validate_reference_type(reference_type)
    return redirect(f"/add_reference?type={reference_type}")

@app.route("/create_reference", methods=["POST"])
def create_reference():
    """Validate and save a submitted reference of the selected type."""
    reference_type = request.form.get("reference_type", "book")
    return _create_reference(reference_type)

@app.route("/desktop")
def desktop():
    """Show the retro desktop prototype."""
    return render_template("desktop.html")

@app.route("/reference/<int:reference_id>")
def show_reference(reference_id):
    """Render the detail page for a book reference."""
    return _show_reference("book", reference_id)

@app.route("/reference/<reference_type>/<int:reference_id>")
def show_reference_type(reference_type, reference_id):
    """Render the detail page for a reference of the given type."""
    return _show_reference(reference_type, reference_id)

@app.route("/bibtex/<int:reference_id>")
def bibtex_entry(reference_id):
    """Render the BibTeX entry for a book reference."""
    return _bibtex_entry("book", reference_id)

@app.route("/bibtex/<reference_type>/<int:reference_id>")
def bibtex_entry_type(reference_type, reference_id):
    """Render the BibTeX entry for a reference of the given type."""
    return _bibtex_entry(reference_type, reference_id)

@app.route("/edit_reference/<int:reference_id>")
def edit_reference(reference_id):
    """Render the edit form for a book reference."""
    return _edit_reference("book", reference_id)

@app.route("/edit_reference/<reference_type>/<int:reference_id>")
def edit_reference_type(reference_type, reference_id):
    """Render the edit form for a reference of the given type."""
    return _edit_reference(reference_type, reference_id)

@app.route("/update_reference", methods=["POST"])
def update_reference():
    """Validate and update a submitted reference."""
    reference_type = request.form.get("reference_type", "book")
    return _update_reference(reference_type)

@app.route("/delete_reference/<int:reference_id>", methods=["GET", "POST"])
def delete_reference(reference_id):
    """Render the delete confirmation page or delete a book reference."""
    return _delete_reference("book", reference_id)

@app.route(
    "/delete_reference/<reference_type>/<int:reference_id>",
    methods=["GET", "POST"],
)
def delete_reference_type(reference_type, reference_id):
    """Render the delete page or delete a reference of the given type."""
    return _delete_reference(reference_type, reference_id)

# testausta varten oleva reitti
if test_env:
    @app.route("/reset_db")
    def reset_database():
        """Clear reference data for tests."""
        reset_db()
        return jsonify({"message": "db reset"})
