from pathlib import Path
from flask import redirect, render_template, request, jsonify, flash, Response
from sqlalchemy.exc import IntegrityError
from db_helper import migrate_reference_columns, reset_db
from config import app, db, test_env
from entities.book import Book
from entities.article import Article
from entities.inproceeding import Inproceeding
with app.app_context():
    migrate_reference_columns(db.engine)
from bibtex_export import references_to_bibtex
from repositories.book_repository import create_book, get_books
from repositories.reference_repository import (
    get_references, get_reference,
    update_reference, delete_reference, get_update_mainview, save_reference_note
)
from repositories.article_repository import create_article, get_articles
from repositories.inproceeding_repository import create_inproceeding, get_inproceedings

@app.template_filter("bibtex")
def reference_to_bibtex(reference):
    return references_to_bibtex([reference])


REFERENCE_FIELD_LIMITS = {
    "type": ("Type", 20),
    "citation_key": ("Citation key", 100),
    "author": ("Author", 200),
    "title": ("Title", 250),
    "publishing_year": ("Publishing year", 4),
    "publisher": ("Publisher", 200),
    "journal": ("Journal", 200),
    "volume": ("Volume", 50),
    "pages": ("Pages", 50),
    "booktitle": ("Book title", 250),
    "txtnote": ("Note", 500),
}


def reference_length_errors(values):
    return [
        f"{label} must be {limit} characters or fewer."
        for field, (label, limit) in REFERENCE_FIELD_LIMITS.items()
        if values.get(field) is not None and len(values[field]) > limit
    ]

@app.route("/")
def index():
    return redirect("/view_references")

@app.route("/view_references", methods=["GET", "POST"])
def view_references():
    all_references = get_references()
    return render_template("references.html", references=all_references)

@app.route("/view_books", methods=["GET", "POST"])
def view_books():
    all_books = get_books()
    return render_template("books.html", books=all_books)

@app.route("/view_articles", methods=["GET", "POST"])
def view_articles():
    all_articles = get_articles()
    return render_template("articles.html", articles=all_articles)

@app.route("/view_inproceedings", methods=["GET", "POST"])
def view_inproceedings():
    all_inproceedings = get_inproceedings()
    return render_template("inproceedings.html", inproceedings=all_inproceedings)


@app.route("/new_reference")
def new_reference():
    stickers = get_stickers()
    return render_template("new_reference.html", stickers=stickers)

def get_stickers():
    sticker_directory = Path(app.static_folder) / "stickers"
    if not sticker_directory.is_dir():
        return []
    return [
        f"stickers/{sticker.name}"
        for sticker in sorted(sticker_directory.iterdir())
        if sticker.is_file() and sticker.suffix.lower() in {
            ".png", ".jpg", ".jpeg", ".gif", ".webp"
        }
    ]

@app.route("/create_reference", methods=["POST"])
def reference_creation():
    reference_type = request.form.get("type")
    citation_key = request.form.get("citation_key")
    author = request.form.get("author")
    title = request.form.get("title")
    publishing_year = request.form.get("publishing_year")
    publisher = request.form.get("publisher")
    journal = request.form.get("journal")
    volume = request.form.get("volume")
    pages = request.form.get("pages")
    booktitle = request.form.get("booktitle")
    sticker = request.form.get("sticker")

    length_errors = reference_length_errors(request.form)
    if length_errors:
        for error in length_errors:
            flash(error)
        return redirect("/new_reference")

    if not publishing_year or not publishing_year.isdigit():
        flash("Publishing year must contain digits only.")
        return redirect("/new_reference")

    if sticker and sticker not in get_stickers():
        flash("Choose a valid sticker.")
        return redirect("/new_reference")

    if not citation_key or not author or not title or not publishing_year:
        print("Validation failed!")
        flash("Fill in all the fields")
        return redirect("/new_reference")

    if reference_type == "book":
        if not publisher:
            print("Validation failed!")
            flash("Fill in all the fields")
            return redirect("/new_reference")

        reference = Book(
            citation_key,
            author,
            title,
            "",
            publishing_year,
            publisher
        )

        create_reference_for_type = create_book

    elif reference_type == "article":
        if not journal or not volume or not pages:
            print("Validation failed!")
            flash("Fill in all the fields")
            return redirect("/new_reference")

        reference = Article(
            citation_key,
            author,
            title,
            "",
            journal,
            publishing_year,
            volume,
            pages
        )

        create_reference_for_type = create_article

    elif reference_type == "inproceedings":
        if not booktitle:
            print("Validation failed!")
            flash("Fill in all the fields")
            return redirect("/new_reference")

        reference = Inproceeding(
            citation_key,
            author,
            title,
            "",
            publishing_year,
            booktitle
        )

        create_reference_for_type = create_inproceeding

    else:
        flash("Unknown reference type")
        return redirect("/new_reference")

    try:
        reference.sticker = sticker
        create_reference_for_type(reference)
        return redirect("/view_references")
    except IntegrityError:
        flash("A reference with that citation key already exists.")
    except Exception as error:  # pylint: disable=broad-exception-caught
        flash(str(error))

    return redirect("/new_reference")

@app.route("/save_reference_note/<int:reference_id>", methods=["POST"])
def save_note(reference_id):
    note = request.form.get("txtnote", "").strip()
    length_errors = reference_length_errors({"txtnote": note})
    if length_errors:
        for error in length_errors:
            flash(error)
        return redirect("/view_references")
    save_reference_note(reference_id, note)
    return redirect("/view_references")

@app.route("/edit_reference/<int:reference_id>", methods=["GET", "POST"])
def edit_reference(reference_id):
    reference = get_reference(reference_id)
    if reference is None:
        return "Reference not found", 404
    stickers = get_stickers()
    if request.method == "POST":
        updated_reference = {
            "type": request.form.get("type", "").strip(),
            "citation_key": request.form.get("citation_key", "").strip(),
            "author": request.form.get("author", "").strip() or None,
            "title": request.form.get("title", "").strip(),
        }
        length_errors = reference_length_errors(request.form)
        if length_errors:
            for error in length_errors:
                flash(error)
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 400

        sticker = request.form.get("sticker") or None
        if sticker and sticker not in stickers:
            flash("Choose a valid sticker.")
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 400
        updated_reference["sticker"] = sticker
        publishing_year = request.form.get("publishing_year", "").strip()
        publisher = request.form.get("publisher", "").strip()

        if reference.type == "article":
            journal = request.form.get("journal", "").strip()
            volume = request.form.get("volume", "").strip()
            pages = request.form.get("pages", "").strip()
            if not journal or not volume or not pages:
                flash("Journal, volume, and pages are required.")
                return render_template(
                    "edit_reference.html", reference=reference, stickers=stickers
                ), 400
            updated_reference.update({
                "journal": journal,
                "volume": volume,
                "pages": pages,
            })

        if reference.type == "inproceeding":
            booktitle = request.form.get("booktitle", "").strip()
            if not booktitle:
                flash("Book title is required.")
                return render_template(
                    "edit_reference.html", reference=reference, stickers=stickers
                ), 400
            updated_reference["booktitle"] = booktitle

        if (not updated_reference["type"]
            or not updated_reference["citation_key"]
            or not updated_reference["title"]
        ):
            flash("Type, citation key, and title are required.")
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 400

        try:
            updated_reference["publishing_year"] = int(publishing_year) if publishing_year else None
        except ValueError:
            flash("Publishing year must be a number.")
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 400

        if reference.publisher is not None and not publisher:
            flash("Publisher is required.")
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 400

        try:
            if not update_reference(
                reference_id,
                updated_reference,
                publisher if reference.publisher is not None else None
            ):
                return "Reference not found", 404
        except IntegrityError:
            flash("A reference with that citation key already exists.")
            return render_template(
                "edit_reference.html", reference=reference, stickers=stickers
            ), 409

        return redirect("/view_references")

    return render_template(
        "edit_reference.html", reference=reference, stickers=stickers
    )

@app.route("/delete_reference/<int:reference_id>", methods=["POST"])
def delete_reference_route(reference_id):
    delete_reference(reference_id)
    return redirect("/view_references")

@app.route("/export_bibtex")
def export_bibtex():
    references = get_references()

    if "ids" in request.args:
        ids = request.args.get("ids").split(",")
        references = [
            reference for reference in references
            if str(reference.id) in ids
        ]

    content = references_to_bibtex(references)

    return Response(
        content,
        mimetype="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=references.bib"
        }
    )

@app.route("/update_mainview", methods=["POST"])
def update_mainview():
    json_data = request.get_json()
    print("Received JSON data:", json_data)  # Debugging line
    # Implementation for updating the main view
    # return jsonify({ "message": "Main view updated successfully" })
    all_references = get_update_mainview(json_data)
    return render_template("references.html", references=all_references)


# testausta varten oleva reitti
if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({ 'message': "db reset" })
