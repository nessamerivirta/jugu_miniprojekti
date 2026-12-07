import unittest

from sqlalchemy import create_engine, text

from db_helper import migrate_reference_columns


class TestMigrateReferenceColumns(unittest.TestCase):
    def test_adds_reference_columns_and_preserves_existing_references(self):
        engine = create_engine("sqlite:///:memory:")
        try:
            with engine.begin() as connection:
                connection.execute(text("""
                    CREATE TABLE references_table (
                        id INTEGER PRIMARY KEY,
                        title TEXT NOT NULL
                    )
                """))
                connection.execute(
                    text("INSERT INTO references_table (title) VALUES ('Existing reference')")
                )

            migrate_reference_columns(engine)
            migrate_reference_columns(engine)

            with engine.connect() as connection:
                columns = connection.execute(
                    text("PRAGMA table_info(references_table)")
                ).fetchall()
                reference = connection.execute(
                    text("SELECT title, sticker FROM references_table")
                ).one()

            column_names = {column.name for column in columns}
            self.assertIn("sticker", column_names)
            self.assertIn("note", column_names)
            self.assertEqual(reference.title, "Existing reference")
            self.assertIsNone(reference.sticker)
        finally:
            engine.dispose()
