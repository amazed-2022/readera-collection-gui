#=================================================
# IMPORT
#=================================================
import json
import os
import random
import re

from constants_loader import constants
from datetime import datetime

#=================================================
# CLASSES
#=================================================
class Quote:
    def __init__(self, text: str, page_number: int) -> None:
        self.text = text
        self.page = page_number

    #=================================================
    # string representation
    #=================================================
    def __repr__(self) -> str:
        return f"Quote(text={self.text}, page_number={self.page})"


class Book:
    def __init__(self, title: str) -> None:
        self.title = title
        self.author: str = ""
        self.folder: str = ""
        self.file_id: str = ""
        self.annotation: str = ""
        self.pages_count: int = 0
        self.published_date: int = 0
        self.file_modified_date: datetime = datetime.fromtimestamp(0)
        self.have_read_date: datetime = datetime.fromtimestamp(0)
        self.content_end_page: int = 0
        self.activity_time: int = 0
        self.quotes_per_page: float = 0.0
        self.quotes: list[Quote] = []
        self.short_quotes: list[Quote] = []
        self.selected_quotes_set: set[Quote] = set()
        self.first_q_timestamp: float = 0
        self.last_q_timestamp: float = 0
        self.rating: float = 0.0
        self.ratings_count: float = 0.0

    def add_quote(self, text: str, page_number: int, is_long: bool=False) -> None:
        quote: Quote = Quote(text, page_number)
        if is_long:
            self.quotes.append(quote)
        else:
            self.short_quotes.append(quote)

    def get_all_quotes_list(self) -> list[Quote]:
        return self.quotes + self.short_quotes

    def get_random_q(self) -> tuple[Quote | None, int]:
        all_q: list[Quote] = self.get_all_quotes_list()
        return self._rnd_q(all_q)

    def get_random_short_q(self) -> tuple[Quote | None, int]:
        return self._rnd_q(self.short_quotes)

    def _rnd_q(self, quotes_list: list[Quote]) -> tuple[Quote | None, int]:
        unselected_quotes: list[Quote] = [q for q in quotes_list if q not in self.selected_quotes_set]
        if not unselected_quotes:
            return None, 0
        random_quote: Quote = random.choice(unselected_quotes)
        self.selected_quotes_set.add(random_quote)
        return random_quote, len(unselected_quotes) - 1

    def clear_selected_set(self) -> None:
        self.selected_quotes_set.clear()

    #=================================================
    # @property decorator is used to define a method
    # that can be accessed like an attribute
    #=================================================
    @property
    def total_quotes(self) -> int:
        return len(self.quotes) + len(self.short_quotes)

    @property
    def total_short_quotes(self) -> int:
        return len(self.short_quotes)

    @property
    def has_remaining_quotes(self) -> bool:
        return self.remaining_quote_count > 0

    @property
    def has_remaining_short_quotes(self) -> bool:
        return any(q not in self.selected_quotes_set for q in self.short_quotes)

    @property
    def remaining_quote_count(self) -> int:
        return self.total_quotes - len(self.selected_quotes_set)

    @property
    def is_read(self) -> bool:
        return self.have_read_date.year > 1970

    #=================================================
    # string representation
    #=================================================
    def __repr__(self) -> str:
        return f"Book(title={self.title}, quotes={len(self.quotes)})"


class BookCollection:
    def __init__(self) -> None:
        # The Collection is stored as an instance attribute
        self.books: list[Book] = []
        self.books_by_title: dict[str, Book] = {}
        self.books_by_read_year: dict[int, list[Book]] = {}
        self.authors_with_quotes: list[str] = []
        self.folders: dict[str, set] = {}
        self.warnings: list[str] = []

    def get_book_by_title(self, title: str) -> Book | None:
        return self.books_by_title.get(title)

    #=================================================
    # FUNCTION: build The Collection
    #=================================================
    @staticmethod
    def _load_json(filename: str) -> list[dict]:
        with open(filename, "r", encoding="utf8") as file:
            return json.load(file)

    def build_the_collection(self) -> Exception | None:
        # reset state
        self.books = []
        self.books_by_title = {}
        self.books_by_read_year = {}
        self.authors_with_quotes = []
        self.folders = {}

        try:
            data = self._load_json("docs_1.json")
            # larger backups may continue in docs_2.json, docs_3.json, etc.
            number = 2
            while os.path.exists(f"docs_{number}.json"):
                data += self._load_json(f"docs_{number}.json")
                number += 1
        except (FileNotFoundError, json.JSONDecodeError) as error:
            return error

        try:
            collections = self._load_json("colls.json")
        except FileNotFoundError:
            self.warnings.append(
                "Folders file (colls.json) not found, books will be left unassigned."
            )
            collections = []
        except json.JSONDecodeError as error:
            return error

        # get the folders dictionary, each value will be a set of book IDs
        for coll in collections:
            self.folders[coll['data']['coll_title']] = set(coll['docs'])

        for doc in data:
            if doc['data']['doc_active'] == 1:
                raw_title: str = doc['data']['doc_file_name_title']
                # remove leading digits, punctuation and spaces, but keep any letter (incl. accented)
                book_title: str = re.sub(r"^[\W\d_]+", "", raw_title) or raw_title

                # handle renamed books, book_title is the default return
                book_title = constants.BOOK_RENAME_DICTIONARY.get(book_title, book_title)

                # remove zero-width spaces and truncate long titles
                book_title = book_title.replace('\u200b', '').strip()
                if len(book_title) > 70:
                    book_title = book_title[:68].rsplit(" ", 1)[0] + ".."

                # add the book to The Collection (which is a list of instances)
                this_book: Book = Book(book_title)
                self.books.append(this_book)

                # store additional data
                this_book.file_id = doc['uri']
                # fall back to a placeholder when the author is missing or blank
                raw_author = doc['data'].get('user_authors') or doc['data'].get('doc_authors')
                this_book.author = (raw_author or "").strip() or "Unknown author"
                this_book.annotation = doc['data'].get('doc_annotation', "")

                # store file date as a date object, activity time as a simple timestamp
                modified_ms: int = doc['data'].get('file_modified_time') or 0
                aux_date: datetime = datetime.fromtimestamp(modified_ms / 1000)
                this_book.file_modified_date = aux_date
                this_book.activity_time = doc['data'].get('doc_activity_time') or 0

                # get the folder, if available
                this_book.folder = "unassigned"
                if self.folders:
                    for folder, ids in self.folders.items():
                        if this_book.file_id in ids:
                            this_book.folder = folder
                            break

                # get pages count if available
                try:
                    doc_data: dict = json.loads(doc['data']['doc_position'])
                    this_book.pages_count = doc_data['pagesCount']
                except (KeyError, ValueError, IndexError, TypeError, AttributeError):
                    this_book.pages_count = 0

                # get goodreads data if available
                try:
                    review_note: str = doc['reviews'][0]['note_body']
                    review_data = [item.strip() for item in review_note.split(';')]

                    this_book.published_date = int(review_data[0])
                    this_book.rating = float(review_data[1])
                    this_book.ratings_count = float(review_data[2].replace('k', '.'))

                    for item in review_data[3:]:
                        if item.startswith("cep:"):
                            this_book.content_end_page = int(item[4:])

                except (KeyError, ValueError, IndexError, TypeError, AttributeError):
                    this_book.published_date = 0
                    this_book.rating = 0.0
                    this_book.ratings_count = 0.0
                    this_book.content_end_page = 0

                # get the citations
                if len(doc['citations']) > 0:
                    quote_dates: list[int] = []
                    for citation in doc['citations']:
                        q_is_long: bool = len(citation['note_body']) > constants.MAX_CHAR_IN_SHORT_QUOTE
                        this_book.add_quote(citation['note_body'], citation['note_page'], q_is_long)
                        quote_dates.append(citation['note_insert_time'])

                    # sort the dates list to easily access first and last, convert to seconds
                    quote_dates.sort()
                    this_book.first_q_timestamp = quote_dates[0] / 1000
                    this_book.last_q_timestamp = quote_dates[-1] / 1000

                    # calculate the q/p ratio, avoid division by zero
                    if this_book.pages_count > 0:
                        this_book.quotes_per_page = round(this_book.total_quotes / this_book.pages_count, 2)

                # check if current doc was finished or not
                read_at_ms: int = doc['data'].get('doc_have_read_time') or 0
                read_at_timestamp: float = read_at_ms / 1000
                if read_at_ms != 0:
                    if this_book.title in constants.EXCEPTION_TITLES_FOR_READ_DATE:
                        aux_date = datetime.fromtimestamp(constants.EXCEPTION_DATE_FOR_READ_DATE)
                    elif ((this_book.last_q_timestamp - this_book.first_q_timestamp) > constants.ONE_DAY_IN_SECONDS and
                        this_book.title not in constants.EXCLUDED_TITLES_FROM_READ_DATE ):
                        # sanity check for doc have read time
                        if (read_at_timestamp - this_book.last_q_timestamp) < constants.MAX_SEC_BETWEEN_LAST_QUOTE_AND_READ_DATE:
                            aux_date = datetime.fromtimestamp(read_at_timestamp)
                        else:
                            aux_date = datetime.fromtimestamp(this_book.last_q_timestamp)
                    else:
                        # use default date
                        aux_date = datetime.fromtimestamp(constants.DEFAULT_DATE_FOR_READ_DATE)
                else:
                    aux_date = datetime.fromtimestamp(0)

                # add the constructed date
                this_book.have_read_date = aux_date


        # alphabetical order by title
        self.books.sort(key=lambda bk: bk.title)

        # gather books into dictionaries and authors into a set
        authors_set = set()
        for book in self.books:
            self.books_by_title[book.title] = book

            # group books by read year, excluding unread books
            if book.have_read_date != datetime.fromtimestamp(0):
                self.books_by_read_year.setdefault(book.have_read_date.year, []).append(book)

            if book.total_quotes > 0:
                authors_set.add(book.author)

        # sort them alphabetically
        self.authors_with_quotes = sorted(authors_set)

        return None
