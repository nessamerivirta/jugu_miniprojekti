class Book: # pylint: disable=too-many-instance-attributes, too-few-public-methods
    def __init__(self, citation_key, author, title, note, publishing_year, publisher):
        self.type = "book"
        self.citation_key = citation_key
        self.author = author
        self.title = title
        self.note = note
        self.publishing_year = publishing_year
        self.publisher = publisher
