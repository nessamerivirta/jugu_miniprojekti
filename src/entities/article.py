class Article: # pylint: disable=too-many-instance-attributes, too-few-public-methods
    def __init__(   # pylint: disable=too-many-arguments, too-many-positional-arguments
        self, citation_key, author, title, note, journal, publishing_year, volume, pages):
        self.type = "article"
        self.citation_key = citation_key
        self.author = author
        self.title = title
        self.note = note
        self.journal = journal
        self.publishing_year = publishing_year
        self.volume = volume
        self.pages = pages
