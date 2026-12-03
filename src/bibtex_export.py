def book_to_bibtex(book):
    return (
        f"@book{{{book.citation_key},\n"
        f"    author = {{{book.author}}},\n"
        f"    title = {{{book.title}}},\n"
        f"    year = {{{book.publishing_year}}},\n"
        f"    publisher = {{{book.publisher}}}\n"
        "}"
    )

def article_to_bibtex(article):
    return (
        f"@article{{{article.citation_key},\n"
        f"    author = {{{article.author}}},\n"
        f"    title = {{{article.title}}},\n"
        f"    year = {{{article.publishing_year}}},\n"
        f"    journal = {{{article.journal}}},\n"
        f"    volume = {{{article.volume}}},\n"
        f"    pages = {{{article.pages}}}\n"
        "}"
    )

def inproceeding_to_bibtex(inproceedings):
    return (
        f"@inproceedings{{{inproceedings.citation_key},\n"
        f"    author = {{{inproceedings.author}}},\n"
        f"    title = {{{inproceedings.title}}},\n"
        f"    year = {{{inproceedings.publishing_year}}},\n"
        f"    booktitle = {{{inproceedings.booktitle}}}\n"
        "}"
    )

def references_to_bibtex(references):
    entries = []

    for reference in references:
        if reference.type == "book":
            entries.append(book_to_bibtex(reference))
        elif reference.type == "article":
            entries.append(article_to_bibtex(reference))
        elif reference.type in ("inproceeding", "inproceedings"):
            entries.append(inproceeding_to_bibtex(reference))

    return "\n\n".join(entries)
