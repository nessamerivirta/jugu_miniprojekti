import unittest
from types import SimpleNamespace
from unittest.mock import patch

import app as app_module
from repositories.reference_repository import get_references, get_reference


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
            publisher="Existing Publisher",
        )

    def test_edit_page_displays_current_reference(self):
        with patch("app.get_reference", return_value=self.reference):
            response = self.client.get("/edit_reference/5")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'value="existing-key"', response.data)
        self.assertIn(b'value="Existing Author"', response.data)
        self.assertIn(b'value="Existing Title"', response.data)
        self.assertIn(b'value="Existing Publisher"', response.data)

    def test_submitting_edit_updates_reference(self):
        with (
            patch("app.get_reference", return_value=self.reference),
            patch("app.update_reference", return_value=True) as update_reference,
        ):
            response = self.client.post(
                "/edit_reference/5",
                data={
                    "type": "book",
                    "citation_key": "updated-key",
                    "author": "Updated Author",
                    "title": "Updated Title",
                    "publishing_year": "2024",
                    "publisher": "Updated Publisher",
                },
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/view_references")
        update_reference.assert_called_once_with(
            5,
            {
                "type": "book",
                "citation_key": "updated-key",
                "author": "Updated Author",
                "title": "Updated Title",
                "publishing_year": 2024,
            },
            "Updated Publisher",
        )

class TestGetReferences(unittest.TestCase):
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
    

if __name__ == "__main__":
    unittest.main()
