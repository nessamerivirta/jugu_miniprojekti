from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from config import db

def create_reference(reference):
    sql = text("""
            INSERT INTO references_table
            (type, citation_key, author, title, publishing_year, sticker)
            VALUES
            (:type, :citation_key, :author, :title, :publishing_year, :sticker)
        """)

    try:
        db.session.execute(sql, {
                "type": reference.type,
                "citation_key": reference.citation_key,
                "author": reference.author,
                "title": reference.title,
                "publishing_year": reference.publishing_year,
                "sticker": getattr(reference, "sticker", None),
            })
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise

def get_references():
    sql = text("""
        SELECT references_table.id, references_table.type,
               references_table.citation_key, references_table.title,
               references_table.author, references_table.publishing_year,
               references_table.sticker, references_table.note,
               books.publisher,
               articles.journal, articles.volume, articles.pages,
               inproceedings.booktitle
        FROM references_table
        LEFT JOIN books ON books.reference_id = references_table.id
        LEFT JOIN articles ON articles.reference_id = references_table.id
        LEFT JOIN inproceedings ON inproceedings.reference_id = references_table.id
        ORDER BY references_table.author, references_table.publishing_year
    """)
    return db.session.execute(sql).fetchall()

def get_reference(reference_id):
    sql = text("""
        SELECT references_table.id, references_table.type,
               references_table.citation_key, references_table.title,
               references_table.author, references_table.publishing_year,
               references_table.sticker, references_table.note,
               books.publisher,
               articles.journal, articles.volume, articles.pages,
               inproceedings.booktitle
        FROM references_table
        LEFT JOIN books ON books.reference_id = references_table.id
        LEFT JOIN articles ON articles.reference_id = references_table.id
        LEFT JOIN inproceedings ON inproceedings.reference_id = references_table.id
        WHERE references_table.id = :reference_id
        """)
    return db.session.execute(sql, {"reference_id": reference_id}).fetchone()

def save_reference_note(reference_id, note):
    sql = text("""
        UPDATE references_table
        SET note = :note
        WHERE id = :reference_id
    """)
    try:
        db.session.execute(sql, {"reference_id": reference_id, "note": note})
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise

def update_reference(reference_id, reference, publisher=None):
    sql = text("""
        UPDATE references_table
        SET type = :type,
            citation_key = :citation_key,
            author = :author,
            title = :title,
            publishing_year = :publishing_year,
            sticker = :sticker,
            note = COALESCE(:note, note)
        WHERE id = :reference_id
    """)
    try:
        result = db.session.execute(sql, {
            "reference_id": reference_id,
            "type": reference["type"],
            "citation_key": reference["citation_key"],
            "author": reference["author"],
            "title": reference["title"],
            "publishing_year": reference["publishing_year"],
            "sticker": reference.get("sticker"),
            "note": reference.get("note")
        })

        if result.rowcount == 0:
            db.session.rollback()
            return False

        if publisher is not None:
            db.session.execute(text("""
                UPDATE books
                SET publisher = :publisher
                WHERE reference_id = :reference_id
            """), {"reference_id": reference_id, "publisher": publisher})

        if "journal" in reference:
            db.session.execute(text("""
                UPDATE articles
                SET journal = :journal,
                    volume = :volume,
                    pages = :pages
                WHERE reference_id = :reference_id
            """), {
                "reference_id": reference_id,
                "journal": reference["journal"],
                "volume": reference["volume"],
                "pages": reference["pages"],
            })

        if "booktitle" in reference:
            db.session.execute(text("""
                UPDATE inproceedings
                SET booktitle = :booktitle
                WHERE reference_id = :reference_id
            """), {
                "reference_id": reference_id,
                "booktitle": reference["booktitle"],
            })

        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise

    return True

def delete_reference(reference_id):
    sql = text("""
        DELETE FROM references_table
        WHERE id = :reference_id
    """)
    db.session.execute(sql, {"reference_id": reference_id})
    db.session.commit()

def get_update_mainview(json_data):
    type_filter = json_data.get("type", {})
    author_filter = json_data.get("author", {})
    title_filter = json_data.get("title", {})
    year_filter = json_data.get("publishing_year", {})
    sticker_value = json_data.get("sticker") or ""
    if isinstance(sticker_value, dict):
        sticker_value = sticker_value.get("value") or ""

    sql = text("""
        SELECT r.id, r.type,
               r.citation_key, r.title,
               r.author, r.publishing_year,
               r.sticker, r.note,
               b.publisher,
               a.journal, a.volume, a.pages,
               i.booktitle
        FROM references_table as r
        LEFT JOIN books as b ON b.reference_id = r.id
        LEFT JOIN articles as a ON a.reference_id = r.id
        LEFT JOIN inproceedings as i ON i.reference_id = r.id
        WHERE
            (:filter_type = 0 OR :type = '' OR r.type = :type) AND
            (:filter_author = 0 OR :author = '%%' OR r.author LIKE :author) AND
            (:filter_title = 0 OR :title = '%%' OR r.title LIKE :title) AND
            (:filter_year = 0 OR :publishing_year = '' OR r.publishing_year = :publishing_year) AND
            (:sticker = '' OR r.sticker = :sticker)
        ORDER BY r.author, r.publishing_year
        """)

    return db.session.execute(sql, {
        "filter_type": type_filter.get("enabled", False),
        "filter_author": author_filter.get("enabled", False),
        "filter_title": title_filter.get("enabled", False),
        "filter_year": year_filter.get("enabled", False),
        "type": type_filter.get("value", "").strip(),
        "author": f"%{author_filter.get('value', '').strip()}%",
        "title": f"%{title_filter.get('value', '').strip()}%",
        "publishing_year": year_filter.get("value", "").strip(),
        "sticker": sticker_value.strip()
    }).fetchall()
