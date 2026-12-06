import unittest
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from sqlalchemy.exc import IntegrityError
import app as app_module
from repositories.reference_repository import (
    get_references, get_reference, create_reference,
    update_reference, delete_reference, get_update_mainview)

class TestStickerDiscovery(unittest.TestCase):
    def test_missing_sticker_directory_returns_empty_list(self):
        with TemporaryDirectory() as temporary_directory:
            original_static_folder = app_module.app.static_folder
            app_module.app.static_folder = temporary_directory
            try:
                self.assertEqual(app_module.get_stickers(), [])
            finally:
                app_module.app.static_folder = original_static_folder

class TestEditReference(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()
        self.reference = SimpleNamespace(
            id=5,
            type="book",
            citation_key="existing-key",
            author="Existing Author",
            title="Existing Title",
            publishing_year=2020,
            sticker="stickers/banana.png",
            publisher="Existing Publisher",
        )

    def test_edit_page_displays_current_reference(self):
        with patch("app.get_reference", return_value=self.reference):
            response = self.client.get("/edit_reference/5")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="existing-key"', response.data)
        self.assertIn(b'value="stickers/banana.png"', response.data)
        sticker_input = response.data.split(b'value="stickers/banana.png"', 1)[1]
        self.assertIn(b"checked", sticker_input.split(b">", 1)[0])
        self.assertIn(b'value="Existing Author"', response.data)
        self.assertIn(b'value="Existing Title"', response.data)
        self.assertIn(b'value="Existing Publisher"', response.data)

    def test_submitting_edit_updates_reference(self):
        with (
            patch("app.get_reference", return_value=self.reference),
            patch("app.update_reference", return_value=True) as mock_update_reference,
        ):
            response = self.client.post(
                "/edit_reference/5",
                data={
                    "type": "book",
                    "citation_key": "updated-key",
                    "author": "Updated Author",
                    "title": "Updated Title",
                    "publishing_year": "2024",
                    "sticker": "stickers/coffee.png",
                    "publisher": "Updated Publisher",
                },
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/view_references")
        mock_update_reference.assert_called_once_with(
            5,
            {
                "type": "book",
                "citation_key": "updated-key",
                "author": "Updated Author",
                "title": "Updated Title",
                "publishing_year": 2024,
                "sticker": "stickers/coffee.png",
            },
            "Updated Publisher",
        )

    def test_edit_rejects_fields_that_exceed_the_length_limit(self):
        with (
            patch("app.get_reference", return_value=self.reference),
            patch("app.update_reference") as mock_update_reference,
        ):
            response = self.client.post(
                "/edit_reference/5",
                data={
                    "type": "book",
                    "citation_key": "existing-key",
                    "author": "Existing Author",
                    "title": "T" * 251,
                    "publishing_year": "2024",
                    "publisher": "Existing Publisher",
                },
            )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"Title must be 250 characters or fewer.", response.data)
        mock_update_reference.assert_not_called()

    def test_create_rejects_fields_that_exceed_the_length_limit(self):
        with patch("app.create_book") as mock_create_book:
            response = self.client.post(
                "/create_reference",
                data={
                    "type": "book",
                    "citation_key": "test-key",
                    "author": "Author",
                    "title": "T" * 251,
                    "publishing_year": "2024",
                    "publisher": "Publisher",
                },
                follow_redirects=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Title must be 250 characters or fewer.", response.data)
        mock_create_book.assert_not_called()

    def test_note_rejects_text_that_exceeds_the_length_limit(self):
        with (
            patch("app.save_reference_note") as mock_save_note,
            patch("app.get_references", return_value=[]),
        ):
            response = self.client.post(
                "/save_reference_note/5",
                data={"txtnote": "N" * 501},
                follow_redirects=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Note must be 500 characters or fewer.", response.data)
        mock_save_note.assert_not_called()

class TestGetReferences(unittest.TestCase):
    def setUp(self):
        self.reference = SimpleNamespace(
            id=1,
            type="book",
            citation_key="martin2008",
            title="Clean Code",
            author="Robert C. Martin",
            publishing_year=2008,
            sticker=None,
            publisher="Prentice Hall",
        )

    @patch("repositories.reference_repository.db")
    def test_returns_rows_from_database(self, mock_db):
        mock_db.session.execute.return_value.fetchall.return_value = [self.reference]

        references = get_references()

        self.assertEqual(references, [self.reference])
        mock_db.session.execute.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_returns_empty_list_when_no_references(self, mock_db):
        mock_db.session.execute.return_value.fetchall.return_value = []

        self.assertEqual(get_references(), [])

class TestGetReference(unittest.TestCase):
    def setUp(self):
        self.reference = SimpleNamespace(
            id=1,
            type="book",
            citation_key="martin2008",
            title="Clean Code",
            author="Robert C. Martin",
            publishing_year=2008,
            publisher="Prentice Hall",
        )

    @patch("repositories.reference_repository.db")
    def test_returns_the_reference_from_database(self, mock_db):
        mock_db.session.execute.return_value.fetchone.return_value = self.reference

        result = get_reference(1)

        self.assertEqual(result, self.reference)

    @patch("repositories.reference_repository.db")
    def test_passes_reference_id_to_query(self, mock_db):
        get_reference(42)

        parameters = mock_db.session.execute.call_args[0][1]
        self.assertEqual(parameters, {"reference_id": 42})

    @patch("repositories.reference_repository.db")
    def test_returns_none_when_reference_does_not_exist(self, mock_db):
        mock_db.session.execute.return_value.fetchone.return_value = None

        self.assertIsNone(get_reference(999))

class TestCreateReference(unittest.TestCase):
    def setUp(self):
        self.reference = SimpleNamespace(
            type="book",
            citation_key="martin2008",
            title="Clean Code",
            author="Robert C. Martin",
            publishing_year=2008,
            sticker=None,
        )

    @patch("repositories.reference_repository.db")
    def test_executes_insert_query_once(self, mock_db):
        create_reference(self.reference)

        mock_db.session.execute.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_passes_reference_fields_to_query(self, mock_db):
        create_reference(self.reference)

        parameters = mock_db.session.execute.call_args[0][1]
        self.assertEqual(parameters, {
            "type": "book",
            "citation_key": "martin2008",
            "author": "Robert C. Martin",
            "title": "Clean Code",
            "publishing_year": 2008,
            "sticker": None,
        })

    @patch("repositories.reference_repository.db")
    def test_query_inserts_into_references_table(self, mock_db):
        create_reference(self.reference)

        sql = str(mock_db.session.execute.call_args[0][0])
        self.assertIn("INSERT INTO references_table", sql)

    @patch("repositories.reference_repository.db")
    def test_commits_the_session(self, mock_db):
        create_reference(self.reference)

        mock_db.session.commit.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_commits_after_executing_query(self, mock_db):
        create_reference(self.reference)

        call_names = [call[0] for call in mock_db.session.method_calls]
        self.assertEqual(call_names, ["execute", "commit"])

    @patch("repositories.reference_repository.db")
    def test_does_not_commit_when_execute_fails(self, mock_db):
        mock_db.session.execute.side_effect = Exception("db error")

        with self.assertRaises(Exception):
            create_reference(self.reference)

        mock_db.session.commit.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_returns_none(self, mock_db): # pylint: disable=unused-argument
        self.assertIsNone(create_reference(self.reference))

class TestUpdateReference(unittest.TestCase):   # pylint: disable=too-many-public-methods
    def setUp(self):
        self.reference = {
            "type": "book",
            "citation_key": "martin2008",
            "author": "Robert C. Martin",
            "title": "Clean Code",
            "publishing_year": 2008,
        }

    def _row_found(self, mock_db):
        mock_db.session.execute.return_value.rowcount = 1

    def _row_missing(self, mock_db):
        mock_db.session.execute.return_value.rowcount = 0

    def _executed_sql(self, mock_db):
        return [str(call[0][0]) for call in mock_db.session.execute.call_args_list]

    def _executed_parameters(self, mock_db):
        return [call[0][1] for call in mock_db.session.execute.call_args_list]

    @patch("repositories.reference_repository.db")
    def test_returns_true_when_reference_is_updated(self, mock_db):
        self._row_found(mock_db)

        self.assertTrue(update_reference(1, self.reference))

    @patch("repositories.reference_repository.db")
    def test_updates_references_table_only_by_default(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference)

        mock_db.session.execute.assert_called_once()
        self.assertIn("UPDATE references_table", self._executed_sql(mock_db)[0])

    @patch("repositories.reference_repository.db")
    def test_passes_reference_id_and_fields_to_query(self, mock_db):
        self._row_found(mock_db)

        update_reference(42, self.reference)

        self.assertEqual(self._executed_parameters(mock_db)[0], {
            "reference_id": 42,
            "type": "book",
            "citation_key": "martin2008",
            "author": "Robert C. Martin",
            "title": "Clean Code",
            "note": None,
            "publishing_year": 2008,
            "sticker": None,
        })

    @patch("repositories.reference_repository.db")
    def test_commits_the_session(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference)

        mock_db.session.commit.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_does_not_rollback_on_success(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference)

        mock_db.session.rollback.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_returns_false_when_reference_does_not_exist(self, mock_db):
        self._row_missing(mock_db)

        self.assertFalse(update_reference(999, self.reference))

    @patch("repositories.reference_repository.db")
    def test_rolls_back_when_reference_does_not_exist(self, mock_db):
        self._row_missing(mock_db)

        update_reference(999, self.reference)

        mock_db.session.rollback.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_does_not_commit_when_reference_does_not_exist(self, mock_db):
        self._row_missing(mock_db)

        update_reference(999, self.reference)

        mock_db.session.commit.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_skips_subtype_updates_when_reference_does_not_exist(self, mock_db):
        self._row_missing(mock_db)
        reference = {**self.reference, "journal": "J", "volume": "1", "pages": "1-2",
                     "booktitle": "Proceedings"}

        update_reference(999, reference, publisher="Prentice Hall")

        mock_db.session.execute.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_updates_books_table_when_publisher_given(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference, publisher="Prentice Hall")

        self.assertEqual(mock_db.session.execute.call_count, 2)
        self.assertIn("UPDATE books", self._executed_sql(mock_db)[1])

    @patch("repositories.reference_repository.db")
    def test_passes_publisher_and_reference_id_to_books_query(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference, publisher="Prentice Hall")

        self.assertEqual(self._executed_parameters(mock_db)[1], {
            "reference_id": 1,
            "publisher": "Prentice Hall",
        })

    @patch("repositories.reference_repository.db")
    def test_does_not_update_books_when_publisher_is_none(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference, publisher=None)

        self.assertFalse(any("UPDATE books" in sql for sql in self._executed_sql(mock_db)))

    @patch("repositories.reference_repository.db")
    def test_updates_books_when_publisher_is_empty_string(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference, publisher="")

        self.assertIn("UPDATE books", self._executed_sql(mock_db)[1])

    @patch("repositories.reference_repository.db")
    def test_updates_articles_table_when_journal_in_reference(self, mock_db):
        self._row_found(mock_db)
        reference = {**self.reference, "journal": "Nature", "volume": "12", "pages": "1-10"}

        update_reference(1, reference)

        self.assertEqual(mock_db.session.execute.call_count, 2)
        self.assertIn("UPDATE articles", self._executed_sql(mock_db)[1])

    @patch("repositories.reference_repository.db")
    def test_passes_article_fields_to_articles_query(self, mock_db):
        self._row_found(mock_db)
        reference = {**self.reference, "journal": "Nature", "volume": "12", "pages": "1-10"}

        update_reference(1, reference)

        self.assertEqual(self._executed_parameters(mock_db)[1], {
            "reference_id": 1,
            "journal": "Nature",
            "volume": "12",
            "pages": "1-10",
        })

    @patch("repositories.reference_repository.db")
    def test_does_not_update_articles_without_journal(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference)

        self.assertFalse(any("UPDATE articles" in sql for sql in self._executed_sql(mock_db)))

    @patch("repositories.reference_repository.db")
    def test_updates_inproceedings_table_when_booktitle_in_reference(self, mock_db):
        self._row_found(mock_db)
        reference = {**self.reference, "booktitle": "ICSE 2008"}

        update_reference(1, reference)

        self.assertEqual(mock_db.session.execute.call_count, 2)
        self.assertIn("UPDATE inproceedings", self._executed_sql(mock_db)[1])

    @patch("repositories.reference_repository.db")
    def test_passes_booktitle_to_inproceedings_query(self, mock_db):
        self._row_found(mock_db)
        reference = {**self.reference, "booktitle": "ICSE 2008"}

        update_reference(1, reference)

        self.assertEqual(self._executed_parameters(mock_db)[1], {
            "reference_id": 1,
            "booktitle": "ICSE 2008",
        })

    @patch("repositories.reference_repository.db")
    def test_does_not_update_inproceedings_without_booktitle(self, mock_db):
        self._row_found(mock_db)

        update_reference(1, self.reference)

        self.assertFalse(any("UPDATE inproceedings" in sql for sql in self._executed_sql(mock_db)))

    @patch("repositories.reference_repository.db")
    def test_commits_after_all_queries(self, mock_db):
        self._row_found(mock_db)
        reference = {**self.reference, "journal": "Nature", "volume": "12", "pages": "1-10",
                     "booktitle": "ICSE 2008"}

        update_reference(1, reference, publisher="Prentice Hall")

        call_names = [call[0] for call in mock_db.session.method_calls]
        self.assertEqual(call_names, ["execute", "execute", "execute", "execute", "commit"])

    @patch("repositories.reference_repository.db")
    def test_rolls_back_and_reraises_on_integrity_error(self, mock_db):
        mock_db.session.execute.side_effect = IntegrityError("stmt", {}, Exception("duplicate"))

        with self.assertRaises(IntegrityError):
            update_reference(1, self.reference)

        mock_db.session.rollback.assert_called_once()

    @patch("repositories.reference_repository.db")
    def test_does_not_commit_on_integrity_error(self, mock_db):
        mock_db.session.execute.side_effect = IntegrityError("stmt", {}, Exception("duplicate"))

        with self.assertRaises(IntegrityError):
            update_reference(1, self.reference)

        mock_db.session.commit.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_rolls_back_when_subtype_query_raises_integrity_error(self, mock_db):
        main_result = mock_db.session.execute.return_value
        main_result.rowcount = 1
        mock_db.session.execute.side_effect = [
            main_result,
            IntegrityError("stmt", {}, Exception("constraint")),
        ]

        with self.assertRaises(IntegrityError):
            update_reference(1, self.reference, publisher="Prentice Hall")

        mock_db.session.rollback.assert_called_once()
        mock_db.session.commit.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_does_not_catch_other_exceptions(self, mock_db):
        mock_db.session.execute.side_effect = RuntimeError("connection lost")

        with self.assertRaises(RuntimeError):
            update_reference(1, self.reference)

        mock_db.session.rollback.assert_not_called()

    @patch("repositories.reference_repository.db")
    def test_raises_key_error_when_required_field_missing(self, mock_db):
        self._row_found(mock_db)
        del self.reference["title"]

        with self.assertRaises(KeyError):
            update_reference(1, self.reference)

        mock_db.session.commit.assert_not_called()

class TestDeleteReference(unittest.TestCase):
    @patch("repositories.reference_repository.db")
    def test_passes_reference_id_to_query(self, mock_db):
        delete_reference(7)

        parameters = mock_db.session.execute.call_args[0][1]
        self.assertEqual(parameters, {"reference_id": 7})

    @patch("repositories.reference_repository.db")
    def test_runs_a_delete_statement(self, mock_db):
        delete_reference(7)

        sql = str(mock_db.session.execute.call_args[0][0])
        self.assertIn("DELETE FROM references_table", sql)

    @patch("repositories.reference_repository.db")
    def test_commits_after_executing(self, mock_db):
        delete_reference(7)

        mock_db.session.commit.assert_called_once()
        call_names = [call[0] for call in mock_db.session.method_calls]
        self.assertEqual(call_names, ["execute", "commit"])

class TestGetUpdateMainview(unittest.TestCase):
    def get_parameters(self, mock_db):
        return mock_db.session.execute.call_args[0][1]

    @patch("repositories.reference_repository.db")
    def test_returns_rows_from_database(self, mock_db):
        row = SimpleNamespace(id=1, title="Clean Code")
        mock_db.session.execute.return_value.fetchall.return_value = [row]

        self.assertEqual(get_update_mainview({}), [row])

    @patch("repositories.reference_repository.db")
    def test_empty_json_gives_empty_filters(self, mock_db):
        get_update_mainview({})

        self.assertEqual(self.get_parameters(mock_db), {
            "filter_type": False,
            "filter_author": False,
            "filter_title": False,
            "filter_year": False,
            "type": "",
            "author": "%%",
            "title": "%%",
            "publishing_year": "",
            "sticker": "",
        })

    @patch("repositories.reference_repository.db")
    def test_text_filters_are_wrapped_in_wildcards(self, mock_db):
        get_update_mainview(
            {"author": {'enabled': False, 'value': 'Martin'},
            "title": {'enabled': False, 'value': "Clean"}}
        )

        parameters = self.get_parameters(mock_db)
        self.assertEqual(parameters["author"], "%Martin%")
        self.assertEqual(parameters["title"], "%Clean%")

    @patch("repositories.reference_repository.db")
    def test_type_and_year_are_not_wrapped_in_wildcards(self, mock_db):
        get_update_mainview(
            {"type": {'enabled': False, 'value': 'book'},
            "publishing_year": {'enabled': False, 'value': "2008"}}
        )

        parameters = self.get_parameters(mock_db)
        self.assertEqual(parameters["type"], "book")
        self.assertEqual(parameters["publishing_year"], "2008")

    @patch("repositories.reference_repository.db")
    def test_whitespace_is_stripped(self, mock_db):
        get_update_mainview(
            {"author": {'enabled': False, 'value': "  Martin  "},
            "type": {'enabled': False, 'value': " book "}}
        )

        parameters = self.get_parameters(mock_db)
        self.assertEqual(parameters["author"], "%Martin%")
        self.assertEqual(parameters["type"], "book")

if __name__ == "__main__":
    unittest.main()
