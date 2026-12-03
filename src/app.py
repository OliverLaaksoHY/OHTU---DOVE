"""Flask routes for managing book references."""

import json

from flask import abort, flash, jsonify, redirect, render_template, request

import utils
from bibtex import to_bibtex
from config import app, test_env
from db_helper import reset_db
from repositories.book_reference_repository import (
    db_create_reference,
    db_update_book_reference,
    get_reference_by_id,
    get_references,
    db_delete_reference,
    filter_references,
    get_tags,
)
from repositories.tag_repository import(
    db_add_tag_to_reference,
    get_reference_tag,
    db_update_reference_tag
)
from utils import UserInputError


@app.route("/")
def index():
    """Render references matching the selected year and tag filters."""
    from_year = request.args.get("from_year", "").strip()
    to_year = request.args.get("to_year", "").strip()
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
    if from_year_value is not None or to_year_value is not None or selected_tags:
        references = filter_references(
            from_year_value,
            to_year_value,
            selected_tags,
        )
    else:
        references = get_references()
    return render_template(
        "index.html",
        references=references,
        available_tags=available_tags,
        selected_tags=selected_tags,
        from_year=from_year,
        to_year=to_year,
        has_active_filters=bool(from_year or to_year or selected_tags),
    )

@app.route("/add_reference")
def add_reference():
    """Render the form for adding a reference."""
    return render_template("add_reference.html")

@app.route("/create_reference", methods=["POST"])
def create_reference():
    """Validate and save a submitted reference."""
    title = request.form["title"].strip()
    author = request.form["author"].strip()
    year = request.form["year"]
    tag = request.form.get("tag", "").strip()

    try:
        utils.validate_text_entries([("title", title), ("author", author)])
        utils.validate_year_entry(year)
        reference_id = db_create_reference(title, author, year)
        if tag:
            db_add_tag_to_reference(reference_id, tag)
    except UserInputError as error:
        flash(str(error))
        return redirect("/add_reference")

    return redirect("/")

@app.route("/desktop")
def desktop():
    """Show the retro desktop prototype."""
    return render_template("desktop.html")

@app.route("/reference/<int:reference_id>")
def show_reference(reference_id):
    """Render the detail page for one reference."""
    reference = get_reference_by_id(reference_id)
    tag = get_reference_tag(reference_id)
    if not reference:
        return "Reference not found", 404
    return render_template("show_reference.html", reference=reference, tag=tag)

@app.route("/bibtex/<int:reference_id>")
def bibtex_entry(reference_id):
    """Render the BibTeX entry for one reference."""
    reference = get_reference_by_id(reference_id)
    if not reference:
        return "Reference not found", 404
    bibtex = to_bibtex(reference)
    return render_template(
        "bibtex_entry.html",
        reference=reference,
        bibtex=bibtex,
        bibtex_json=json.dumps(bibtex),
    )

# EDIT REFERENCE BEGING
@app.route("/edit_reference/<int:reference_id>")
def edit_reference(reference_id):
    """Render the edit form for one reference."""
    reference = get_reference_by_id(reference_id)

    if not reference:
        return "Reference not found", 404
    tag = get_reference_tag(reference_id)
    return render_template("edit_reference.html", reference=reference, tag=tag)

@app.route("/update_reference", methods=["POST"])
def update_reference():
    """Validate and update a submitted reference."""
    title = request.form["title"].strip()
    author = request.form["author"].strip()
    year = request.form["year"]
    reference_id = request.form["reference_id"]
    tag = request.form["tag"].strip()

    try:
        utils.validate_text_entries([("title", title), ("author", author)])
        utils.validate_year_entry(year)
        db_update_book_reference(reference_id, title, author, year)
        db_update_reference_tag(reference_id, tag)
    except UserInputError as error:
        flash(str(error))
        return redirect("/edit_reference/" + reference_id)

    return redirect("/")
# EDIT REFERENCE END

@app.route("/delete_reference/<int:reference_id>", methods=["GET", "POST"])
def delete_reference(reference_id):
    """Render the delete confirmation page or delete a reference."""
    reference = get_reference_by_id(reference_id)
    if not reference:
        return "Reference not found", 404

    if request.method == "GET":
        return render_template("delete_reference.html", reference=reference)
    if request.method == "POST" and "delete" in request.form:
        db_delete_reference(reference_id)
        return redirect("/")

    return redirect("/reference/" + str(reference_id))



# testausta varten oleva reitti
if test_env:
    @app.route("/reset_db")
    def reset_database():
        """Clear reference data for tests."""
        reset_db()
        return jsonify({"message": "db reset"})
