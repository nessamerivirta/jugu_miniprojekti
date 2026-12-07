import unittest
from types import SimpleNamespace
from bibtex_export import references_to_bibtex


class TestBibtexExport(unittest.TestCase):
    def test_book_to_bibtex(self):
        book = SimpleNamespace(
            type="book",
            citation_key="martin2008",
            author="Robert C. Martin",
            title="Clean Code",
            publishing_year=2008,
            publisher="Prentice Hall"
        )

        expected = (
            "@book{martin2008,\n"
            "    author = {Robert C. Martin},\n"
            "    title = {Clean Code},\n"
            "    year = {2008},\n"
            "    publisher = {Prentice Hall}\n"
            "}"
        )

        self.assertEqual(references_to_bibtex([book]), expected)

    def test_article_to_bibtex(self):
        article = SimpleNamespace(
            type="article",
            citation_key="smith2020",
            author="John Smith",
            title="Software Testing",
            publishing_year=2020,
            journal="Computer Science",
            volume="5",
            pages="10-20"
        )

        expected = (
            "@article{smith2020,\n"
            "    author = {John Smith},\n"
            "    title = {Software Testing},\n"
            "    year = {2020},\n"
            "    journal = {Computer Science},\n"
            "    volume = {5},\n"
            "    pages = {10-20}\n"
            "}"
        )

        self.assertEqual(references_to_bibtex([article]), expected)

    def test_inproceeding_to_bibtex(self):
        inproceeding = SimpleNamespace(
            type="inproceeding",
            citation_key="brown2024",
            author="Anna Brown",
            title="Software Development",
            publishing_year=2024,
            booktitle="ICSE 2024"
        )

        expected = (
            "@inproceedings{brown2024,\n"
            "    author = {Anna Brown},\n"
            "    title = {Software Development},\n"
            "    year = {2024},\n"
            "    booktitle = {ICSE 2024}\n"
            "}"
        )

        self.assertEqual(references_to_bibtex([inproceeding]), expected)

    def test_empty_references_to_bibtex(self):
        self.assertEqual(references_to_bibtex([]), "")
