class Inproceeding: # pylint: disable=too-many-instance-attributes, too-few-public-methods
    def __init__(   #pylint: disable=too-many-arguments, too-many-positional-arguments
        self, citation_key, author, title, note, publishing_year, booktitle
    ):
        self.type = "inproceeding"
        self.citation_key = citation_key
        self.author = author
        self.title = title
        self.note = note
        self.publishing_year = publishing_year
        self.booktitle = booktitle
