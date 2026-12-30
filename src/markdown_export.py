#=================================================
# IMPORT
#=================================================
import os
import re

from book_collection import Book
from book_utils import get_quotes_sorted_by_page
from datetime import date

#=================================================
# CONSTANTS
#=================================================
EXPORT_FOLDER_NAME = "ReadEra quotes"
# names reserved by Windows, even with an extension
RESERVED_FILE_NAMES = re.compile(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", re.IGNORECASE)

#=================================================
# helper functions
#=================================================
def make_file_name(title: str) -> str:
    """
    Turn a book title into a valid file name (without extension).
    """
    # characters not allowed by Windows, or breaking the links in Obsidian
    name = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]', " ", title)
    name = re.sub(r"\s+", " ", name).strip(" .")
    if not name or RESERVED_FILE_NAMES.fullmatch(name):
        name = f"Book {name}".strip()
    return name

def escape_markdown(line: str) -> str:
    """
    Keep the text as it is, without accidental formatting, tags or lists.
    """
    line = re.sub(r"([\\`*_#<\[])", r"\\\1", line.strip())
    return re.sub(r"^(\d*)([-+.)])(?=\s)", r"\1\\\2", line)

def format_book(book: Book) -> str:
    """
    Build the content of one Markdown file.
    """
    parts = [
        f"# {escape_markdown(book.title)}",
        f"**Author:** {escape_markdown(book.author)}  \n"
        f"**Folder:** {escape_markdown(book.folder)}"
    ]
    for quote in get_quotes_sorted_by_page(book):
        lines = [escape_markdown(line) for line in quote.text.strip().splitlines()]
        parts.append("\n".join(f"> {line}".rstrip() for line in lines))
        parts.append(f"p. {quote.page}")

    return "\n\n".join(parts) + "\n"

def create_export_folder(target_folder: str) -> str:
    """
    Always create a new folder, so earlier exports are never overwritten.
    """
    base = os.path.join(target_folder, f"{EXPORT_FOLDER_NAME} {date.today()}")
    folder = base
    number = 2
    while os.path.exists(folder):
        folder = f"{base} ({number})"
        number += 1
    os.makedirs(folder)
    return folder

#=================================================
# FUNCTION: export the quotes
#=================================================
def export_to_markdown(books: list[Book], target_folder: str) -> tuple[str, int, int]:
    """
    Save one Markdown file for each book with quotes, into a new folder.
    Return the new folder, the number of books and the number of quotes.
    Nothing is created if there are no quotes (the folder is empty then).
    Raise OSError if the files cannot be written.
    """
    books = [book for book in books if book.total_quotes > 0]
    if not books:
        return "", 0, 0

    folder = create_export_folder(target_folder)
    used_names: set[str] = set()
    for book in books:
        # books with the same title need different file names
        base_name = name = make_file_name(book.title)
        number = 2
        while name.lower() in used_names:
            name = f"{base_name} ({number})"
            number += 1
        used_names.add(name.lower())

        with open(os.path.join(folder, f"{name}.md"), "w", encoding="utf8") as file:
            file.write(format_book(book))

    return folder, len(books), sum(book.total_quotes for book in books)
