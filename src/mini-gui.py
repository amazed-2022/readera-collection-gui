#=================================================
# IMPORT
#=================================================
import book_utils
import ctypes
import os
import tkinter as tk
import unicodedata
import webbrowser

from book_collection import BookCollection, Book
from book_statistics import Statistics, StatisticsReporter
from book_utils import SearchMatches
from constants_loader import constants
from quote_manager import QuoteManager, QuoteManagerUI
from tkinter import ttk, messagebox, font

#=================================================
# FILTER PANEL
#=================================================
class FilterPanel(ttk.Frame):

    #=================================================
    # type hints
    #=================================================
    folder_label: ttk.Label
    author_label: ttk.Label
    book_label: ttk.Label
    search_label: ttk.Label
    folders_dropdown: ttk.Combobox
    authors_dropdown: ttk.Combobox
    books_dropdown: ttk.Combobox

    search_hint: str
    search_var: tk.StringVar
    search_entry: ttk.Entry

    def __init__(self, parent, label_font: font.Font):
        super().__init__(parent)

        # search helper variable
        self.search_hint = "Type at least 3 letters to search..."
        self.search_var = tk.StringVar(value=self.search_hint)

        # folder/author/book filters (widgets belong to this Frame and are arranged in _build_layout)
        self.folder_label = ttk.Label(self, text="FOLDER", font=label_font)
        self.author_label = ttk.Label(self, text="AUTHOR", font=label_font)
        self.book_label = ttk.Label(self, text="BOOK", font=label_font)
        self.search_label = ttk.Label(self, text="SEARCH", font=label_font)

        self.folders_dropdown = ttk.Combobox(self, state="readonly")
        self.authors_dropdown = ttk.Combobox(self, state="readonly")
        self.books_dropdown = ttk.Combobox(self, state="readonly")
        self.search_entry = ttk.Entry(self, textvariable=self.search_var)
        self.search_entry.bind("<FocusIn>", self.clear_search_hint)

        self._build_layout()

    def _build_layout(self) -> None:
        grid_opts = {"column": 0, "padx": (0, 20), "pady": 6, "sticky": "w"}
        self.folder_label.grid(row=0, **grid_opts)
        self.author_label.grid(row=1, **grid_opts)
        self.book_label.grid(row=2, **grid_opts)
        self.search_label.grid(row=3, **grid_opts)

        self.folders_dropdown.grid(row=0, column=1, sticky="ew")
        self.authors_dropdown.grid(row=1, column=1, sticky="ew")
        self.books_dropdown.grid(row=2, column=1, sticky="ew")
        self.search_entry.grid(row=3, column=1, sticky="ew")

        # allow dropdown widgets (in column 1) to stretch when space is available
        self.columnconfigure(1, weight=1)

    def set_folders_list(self, folders: list[str]) -> None:
        self.folders_dropdown["values"] = folders

    def set_authors_list(self, authors: list[str]) -> None:
        self.authors_dropdown["values"] = authors

    def set_books_list(self, books: list[str]) -> None:
        self.books_dropdown["values"] = books

    def select_first_all(self) -> None:
        self.select_first_folder()
        self.select_first_author()
        self.select_first_book()

    def select_first_folder(self) -> None:
        self._select_first_value(self.folders_dropdown)

    def select_first_author(self) -> None:
        self._select_first_value(self.authors_dropdown)

    def select_first_book(self) -> None:
        self._select_first_value(self.books_dropdown)

    @staticmethod
    def _select_first_value(combobox: ttk.Combobox) -> None:
        if combobox["values"]:
            combobox.current(0)

    def set_dropdowns_font(self, dropdown_font: font.Font) -> None:
        for dropdown in (
            self.folders_dropdown,
            self.authors_dropdown,
            self.books_dropdown,
        ):
            dropdown.configure(font=dropdown_font)

    def set_on_change_callback(self, callback) -> None:
        self.folders_dropdown.bind("<<ComboboxSelected>>", lambda e: callback("folder"))
        self.authors_dropdown.bind("<<ComboboxSelected>>", lambda e: callback("author"))
        self.books_dropdown.bind("<<ComboboxSelected>>", lambda e: callback("book"))

    def set_search_callback(self, callback) -> None:
        # use lambda to adapt Tkinter's event callback to a query-string callback
        self.search_entry.bind("<Return>", lambda event: callback(self.search_var.get()))

    def clear_search_hint(self, _event) -> None:
        if self.search_var.get() == self.search_hint:
            self.search_var.set("")

    def set_search_hint(self):
        self.search_var.set(self.search_hint)

    @property
    def selected_folder(self) -> str:
        return self.folders_dropdown.get()

    @property
    def selected_author(self) -> str:
        return self.authors_dropdown.get()

    @property
    def selected_book(self) -> str:
        return self.books_dropdown.get()

#=================================================
# MAIN WINDOW
#=================================================
class MainWindow(tk.Tk, QuoteManagerUI):

    #=================================================
    # type hints
    #=================================================
    collection: BookCollection
    quote_manager: QuoteManager

    filtered_books: list[str]
    authors_with_quotes: list[str]

    #===================
    # UI elements
    #===================
    header_frame: ttk.Frame
    filters: FilterPanel
    logo_frame: ttk.Frame
    logo: ttk.Label
    q_counter_frame: ttk.Frame
    text_frame: ttk.Frame
    text_output: tk.Text
    buttons_frame: ttk.Frame
    quotes_remaining_var: tk.StringVar

    every_q_btn: ttk.Button
    random_q_btn: ttk.Button
    delay_source_btn: ttk.Checkbutton
    delay_source_toggle: tk.BooleanVar
    clear_btn: ttk.Button
    reset_btn: ttk.Button

    #=================================================
    # initialization
    #=================================================
    def __init__(self, collection: BookCollection):
        super().__init__()

        #=================================================
        # instance attributes
        #=================================================
        self.collection = collection
        self.stats = Statistics.from_collection(self.collection)

        self.quote_manager = QuoteManager(self)
        self.filtered_books = []
        self.authors_with_quotes = []
        self.quotes_remaining_var = tk.StringVar(value=f"{self.stats.total_quotes_count}")

        #=================================================
        # set up Font objects for the GUI
        #=================================================
        self.default_font: font.Font = font.nametofont("TkDefaultFont").copy()
        self.button_font: font.Font = font.nametofont("TkDefaultFont").copy()
        self.default_font.configure(size=10)
        self.button_font.configure(size=11)

        #=================================================
        # call init and build functions
        #=================================================
        self._init_window()
        self._init_sub_frames()
        self._init_data()
        self._init_filters()
        self._init_buttons()
        self._build_header_frame()
        self._build_text_frame()
        self._build_buttons_frame()
        self._init_signals()

    #=================================================
    # main window
    #=================================================
    def _init_window(self) -> None:
        self.title("mini-gui")

        # look next to this file, not in the current folder
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media", "icon.png")
        if os.path.exists(icon_path):
            try:
                self.icon_img = tk.PhotoImage(file=icon_path)
                self.iconphoto(True, self.icon_img)
            except Exception as e:
                print(f"Warning: Could not load icon: {e}")
        else:
            print(f"Warning: Icon file not found: {icon_path}")

        # main panel
        self.set_default_window_size()
        self.panel = ttk.Frame(self)
        self.panel.pack(fill="both", expand=True)

    def set_default_window_size(self) -> None:
        width = 750
        height = 700

        # get screen size
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # calculate top-left corner coordinates and set geometry
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    #=================================================
    # sub frames
    #=================================================
    def _init_sub_frames(self) -> None:
        self.header_frame = ttk.Frame(self.panel)
        self.text_frame = ttk.Frame(self.panel)
        self.buttons_frame = ttk.Frame(self.panel)

        # grid and configure main panel
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.text_frame.grid(row=1, column=0, sticky="nsew", padx=15)
        self.buttons_frame.grid(row=2, column=0, sticky="ew", pady=18)
        self.panel.rowconfigure(1, weight=1)
        self.panel.columnconfigure(0, weight=1)

        # create FilterPanel (manages filter dropdowns and selection logic)
        self.filters = FilterPanel(self.header_frame, self.default_font)
        # create further sub-frames
        self.q_counter_frame = ttk.Frame(self.header_frame)
        self.logo_frame = ttk.Frame(self.header_frame)

        # grid and configure header frame
        self.filters.grid(row=0, column=0, rowspan=2, sticky="ew", padx=(25, 0))
        self.logo_frame.grid(row=0, column=1, sticky="ew", padx=0)
        self.q_counter_frame.grid(row=1, column=1)
        self.header_frame.columnconfigure(0, weight=15)
        self.header_frame.columnconfigure(1, weight=10)
        self.header_frame.columnconfigure(2, weight=0)

    #=================================================
    # data preparation
    #=================================================
    def _init_data(self) -> None:
        authors_set = set()
        for book in self.collection.books:
            if book.total_quotes > 0:
                self.filtered_books.append(book.title)
                authors_set.add(book.author)
        self.authors_with_quotes = sorted(authors_set)

    #=================================================
    # ComboBox filters (dropdowns)
    #=================================================
    @staticmethod
    def sort_key(folder_name: str) -> str:
        # sort folders ignoring case and diacritics
        return ''.join(
            c for c in unicodedata.normalize('NFD', folder_name)
            if unicodedata.category(c) != 'Mn'
        ).lower()

    def _init_filters(self) -> None:
        self.filters.set_dropdowns_font(self.default_font)

        self.filters.set_folders_list(
            [constants.ANY_FOLDER] +
            sorted(self.collection.folders.keys(), key=self.sort_key)
        )

        self.filters.set_authors_list(
            [constants.ANY_AUTHOR] + self.authors_with_quotes
        )

        self.filters.set_books_list(
            [constants.ANY_BOOK] + self.filtered_books
        )

        self.filters.select_first_all()

    #=================================================
    # init buttons
    #=================================================
    def _init_buttons(self) -> None:
        # custom style
        style = ttk.Style()
        style.configure("Big.TButton", font=self.button_font, padding=(15,15))

        self.every_q_btn = ttk.Button(
            self.buttons_frame,
            text="Print every quote",
            style="Big.TButton"
        )

        self.random_q_btn = ttk.Button(
            self.buttons_frame,
            text="Random quote",
            style="Big.TButton"
        )

        # this will be a special Tkinter variable
        self.delay_source_toggle = tk.BooleanVar(value=False)
        self.delay_source_btn = tk.Checkbutton(
            self.buttons_frame,
            text="Delay source",
            variable=self.delay_source_toggle,
            font=self.default_font,
        )

        self.clear_btn = ttk.Button(
            self.buttons_frame,
            text="Clear",
            style="Big.TButton"
        )

        self.reset_btn = ttk.Button(
            self.buttons_frame,
            text="Reset",
            style="Big.TButton"
        )

    #=================================================
    # header frame
    #=================================================
    def _build_header_frame(self) -> None:
        # filters object (FilterPanel instance) was already created
        # and positioned in header grid, add logo next to them
        string = f"== The Collection =="
        logo_text = f"{'=' * len(string)}\n{string}\n{'=' * len(string)}"
        self.logo = ttk.Label(
            self.logo_frame,
            text=logo_text,
            font=("Consolas", 14),
            anchor="center"
        )
        self.logo.grid(row=0, column=1, sticky="ew")
        self.logo_frame.columnconfigure(0, weight=1)
        self.logo_frame.columnconfigure(1, weight=0)
        self.logo_frame.columnconfigure(2, weight=1)

        # create labels for quotes remaining counter
        q_counter_title = ttk.Label(
            self.q_counter_frame,
            text="Quotes remaining:",
            font=self.default_font,
            justify="center"
        )
        q_counter_value = ttk.Label(
            self.q_counter_frame,
            textvariable=self.quotes_remaining_var,
            font=self.default_font,
            width=8,
            anchor="center",
            relief="sunken"
        )
        q_counter_title.grid(row=0, column=0, padx=(0,10), pady=(0,10))
        q_counter_value.grid(row=0, column=1, pady=(0,10))

    #=================================================
    # text output
    #=================================================
    def _build_text_frame(self) -> None:
        # create text widget and scrollbar
        text_font = font.Font(family="Consolas", size=13)
        self.text_output = tk.Text(
            self.text_frame,
            wrap="word",
            state="disabled",
            font=text_font,
            padx=15,
            pady=15,
            bg="#F0E6C8"
        )

        scrollbar = ttk.Scrollbar(self.text_frame, orient="vertical", command=self.text_output.yview)
        self.text_output.configure(yscrollcommand=scrollbar.set)

        # pack text widget and pack scrollbar to the right
        self.text_output.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # give extra space to text widget, scrollbar column stays fixed
        self.text_frame.grid_rowconfigure(0, weight=1)
        self.text_frame.grid_columnconfigure(0, weight=1)

        # these are used for collection books print
        self.text_output.tag_bind(
            "goodreads_link",
            "<Button-1>",
            self._on_goodreads_click,
        )

        # show hand cursor when hovering over book link
        self.text_output.tag_bind(
            "goodreads_link",
            "<Enter>",
            lambda e: self.text_output.config(cursor="hand2"),
        )

        # restore default cursor when leaving book link
        self.text_output.tag_bind(
            "goodreads_link",
            "<Leave>",
            lambda e: self.text_output.config(cursor=""),
        )

    #=================================================
    # button frame
    #=================================================
    def _build_buttons_frame(self) -> None:
        # left buttons
        self.every_q_btn.grid(row=0, column=0, padx=(25, 0), sticky="ew")
        self.random_q_btn.grid(row=0, column=1, padx=(15, 0), sticky="ew")
        self.delay_source_btn.grid(row=0, column=2, padx=(15, 0))
        # right buttons
        self.clear_btn.grid(row=0, column=4, padx=(15, 0), sticky="ew")
        self.reset_btn.grid(row=0, column=5, padx=(15, 25), sticky="ew")

        self.buttons_frame.columnconfigure(0, weight=1)  # every quote
        self.buttons_frame.columnconfigure(1, weight=1)  # random quote
        self.buttons_frame.columnconfigure(2, weight=0)  # toggle
        self.buttons_frame.columnconfigure(3, weight=10) # spacer
        self.buttons_frame.columnconfigure(4, weight=1)  # clear
        self.buttons_frame.columnconfigure(5, weight=1)  # reset

    #=================================================
    # signals (event bindings)
    #=================================================
    def _init_signals(self) -> None:
        # this method binds change callback for all comboboxes
        self.filters.set_on_change_callback(self._on_dropdown_change)
        self.filters.set_search_callback(self._on_search)

        self.logo.bind("<Button-1>", self._on_logo_left_click)
        self.logo.bind("<Button-3>", self._on_logo_right_click)
        self.text_output.bind("<Button-3>", self._on_text_right_click)

        self.every_q_btn.configure(command=self.quote_manager.print_every_quote)
        self.random_q_btn.configure(command=self.quote_manager.print_random_quote)
        self.delay_source_btn.configure(command=self.quote_manager.on_delay_source_toggle)
        self.clear_btn.configure(command=self.clear_text_output)
        self.reset_btn.configure(command=self.reset)

    #=================================================
    # search
    #=================================================
    def search_in_collection(self, query: str) -> None:

        books_to_search: list[Book] = []
        selected_book = self.filters.selected_book

        if selected_book == constants.ANY_BOOK:
            for title in self.filtered_books:
                book = self.collection.get_book_by_title(title)
                if book is not None:
                    books_to_search.append(book)
        else:
            book = self.collection.get_book_by_title(selected_book)
            if book is not None:
                books_to_search.append(book)

        if not books_to_search:
            self.log("No books to search.")
            return

        matches: SearchMatches = book_utils.search_books(
            books_to_search,
            query
        )

        formatted = book_utils.format_search_results_text(
            matches,
            query,
            highlight_match=True,
            show_headers=len(books_to_search) > 1
        )
        self.log(formatted)
        self.set_quotes_counter('-')

    #=================================================
    # search events
    #=================================================
    def _on_search(self, query: str) -> None:
        self.clear_text_output()

        # special search: list all currently active, unread books
        if query.strip().casefold() == constants.PROP_READING_NOW.casefold():
            self.log_book_list(constants.PROP_READING_NOW)
            self.set_quotes_counter('-')
            return

        # special search: list read durations
        if query.strip().casefold() == constants.PROP_READ_DURATION.casefold():
            self.log_book_list(constants.PROP_READ_DURATION)
            self.set_quotes_counter('-')
            return

        # remove leading and trailing whitespace before length check
        query = query.strip()

        if len(query) < 3:
            self.log("Incorrect input. Please enter at least 3 characters.")
            return
        self.search_in_collection(query)

    #=================================================
    # log functions to the text widget
    #=================================================
    def log(self, message: str, scroll_to_bottom: bool = False) -> None:
        self.text_output.config(state="normal")
        self.text_output.insert("end", f"{message}\n")
        if scroll_to_bottom:
            self.scroll_to_bottom()
        self.text_output.config(state="disabled")

    def get_books_for_list(self, list_mode: str = "") -> list[Book]:

        books = self.collection.books

        # check special list modess
        if list_mode == constants.PROP_READING_NOW:
            return [
                book for book in books
                if book.activity_time != 0 and not book.is_read
            ]

        if list_mode == constants.PROP_READ_DURATION:
            matching_books = [
                    book for book in books
                    if book_utils.qualifies_for_read_duration(book)
            ]

            return sorted(
                matching_books,
                key=lambda b: b.first_q_timestamp,
                reverse=True
            )

        # simply return books matching selected filters
        return [
            book for book in books
            if self._book_matches_filters(
                book,
                self.filters.selected_folder,
                self.filters.selected_author
            )
        ]

    def log_book_list(self, list_mode: str = "") -> None:

        matching_books = self.get_books_for_list(list_mode)

        # print a summary header
        shown = len(matching_books)
        total = len(self.collection.books)
        self.log(f"Book list ({shown} of {total}):\n")

        # this is a special case
        if list_mode == constants.PROP_READ_DURATION:
            for book in matching_books:
                self.log(book_utils.format_duration_line(book))
            return

        self.text_output.config(state="normal")
        for book in matching_books:
            start = self.text_output.index("end-1c")
            self.text_output.insert("end", f"• {book.title}\n")
            end = self.text_output.index("end-1c")

            search_title = book.title.replace(" - ", " ")
            self.text_output.tag_add("goodreads_link", start, end)
            self.text_output.tag_add(f"book_{search_title}", start, end)

        self.text_output.config(state="disabled")

    #=================================================
    # reset
    #=================================================
    def reset(self) -> None:
        reply = messagebox.askyesno(
            "Confirm Reset",
            "Are you sure you want to reset everything?",
            parent=self
        )

        if not reply:
            return

        # rebuild collection and reset dropdowns
        self.collection.build_the_collection()
        self.filters.select_first_all()
        self.filters.set_search_hint()

        # build full dropdown lists again
        self._on_dropdown_change("folder")

        # in Tkinter:
        # command= runs only on user interaction (mouse/keyboard click)
        # .set() changes the associated BooleanVar value only
        # .set() does NOT trigger the command callback
        self.delay_source_toggle.set(False)
        self.clear_text_output()
        self.set_default_window_size()

    #=================================================
    # combobox change
    #=================================================
    def _on_dropdown_change(self, source: str) -> None:
        chosen_folder = self.filters.selected_folder

        if source == "book":
            self.update_quotes_counter()
            # book name should be printed before the first quote
            self.quote_manager.book_header_printed = False
            return

        # update authors dropdown, if folder changed
        if source == "folder":
            if chosen_folder == constants.ANY_FOLDER:
                authors = [constants.ANY_AUTHOR] + self.authors_with_quotes
            else:
                folder_authors = {
                    book.author
                    for book in self.collection.books
                    if book.folder == chosen_folder
                    and book.total_quotes > 0
                }
                folder_authors = sorted(folder_authors)
                authors = [constants.ANY_AUTHOR] + folder_authors

            self.filters.set_authors_list(authors)
            self.filters.select_first_author()

        # gather books for dropdown into a filtered books list
        self.filtered_books = [constants.ANY_BOOK]

        for book in self.collection.books:
            # check selected folder and/or author for matching books
            matches_filter = self._book_matches_filters(
                book,
                chosen_folder,
                self.filters.selected_author
            )

            has_quotes = book.total_quotes > 0

            if matches_filter and has_quotes:
                self.filtered_books.append(book.title)

        # set gathered list and reset dropdown
        self.filters.set_books_list(self.filtered_books)
        self.filters.select_first_book()
        self.update_quotes_counter()

    #=================================================
    # logo clicks
    #=================================================
    def _on_logo_left_click(self, _event) -> None:

        # search for the selected book on Goodreads
        selected_book = self.filters.selected_book
        if selected_book != constants.ANY_BOOK:
            webbrowser.open(
                f"https://www.goodreads.com/search?q="
                f"{selected_book.replace(' - ', ' ').replace(' ', '+')}"
            )
            return

        self.clear_text_output()
        self.log_book_list()

    def _on_logo_right_click(self, _event) -> None:
        self.clear_text_output()
        reporter = StatisticsReporter(self.log)
        reporter.report(
            stats=self.stats,
            collection=self.collection,
            max_short_quote_chars=constants.MAX_CHAR_IN_SHORT_QUOTE,
            omitted_words=constants.WORDS_TO_OMIT_FROM_SEARCH,
            top_n_words=30
        )

    #=================================================
    # text clicks
    #=================================================
    def _on_goodreads_click(self, event) -> None:
        # get text index from clicked mouse position
        index = self.text_output.index(f"@{event.x},{event.y}")
        tags = self.text_output.tag_names(index)

        # find linked book title tag
        for tag in tags:
            if tag.startswith("book_"):
                title = tag.removeprefix("book_")

                url = (
                    "https://www.goodreads.com/search?q="
                    + title.replace(" ", "+")
                )

                webbrowser.open(url)
                return

    def _on_text_right_click(self, event) -> None:
        index = self.text_output.index(f"@{event.x},{event.y}")

        # get keyboard main language
        target_language = self.get_keyboard_language()

        try:
            if (self.text_output.compare("sel.first", "<=", index)
                    and self.text_output.compare(index, "<", "sel.last")):

                selected = self.get_selected_text()

                if selected:
                    url = (
                        f"https://translate.google.com/?sl=auto&tl={target_language}&text="
                        + selected.replace(" ", "+")
                    )
                    webbrowser.open(url)

        except tk.TclError:
            pass

    #=================================================
    # text selection helpers
    #=================================================
    def get_selected_text(self) -> str | None:
        try:
            return self.text_output.get("sel.first", "sel.last")
        except tk.TclError:
            return None

    @staticmethod
    def get_keyboard_language() -> str:
        buffer = ctypes.create_unicode_buffer(9)
        user32 = ctypes.WinDLL("user32")
        user32.GetKeyboardLayoutNameW(buffer)

        layout = buffer.value.upper()

        language_map = {
            "0409": "en",
            "0407": "de",
            "040C": "fr",
            "040E": "hu",
            "0410": "it",
            "0416": "pt",
            "0C0A": "es",
        }

        return language_map.get(layout[-4:], "en")

    #=================================================
    # filter match for a book instance
    #=================================================
    @staticmethod
    def _book_matches_filters(book: Book,
        chosen_folder: str,
        chosen_author: str
    ) -> bool:
        return (
            (chosen_folder == constants.ANY_FOLDER or book.folder == chosen_folder)
            and (chosen_author == constants.ANY_AUTHOR or book.author == chosen_author)
        )

    #=================================================
    # shared helpers (QuoteManager + UI)
    #=================================================
    def clear_text_output(self) -> None:
        self.quote_manager.reset_state()
        self.text_output.config(state="normal")
        self.text_output.delete("1.0", "end")
        self.text_output.config(state="disabled")
        self.update_quotes_counter()

    def update_quotes_counter(self, use_book_total=False) -> None:
        selected_book = self.filters.selected_book

        if selected_book == constants.ANY_BOOK:
            chosen_folder = self.filters.selected_folder
            chosen_author = self.filters.selected_author
            quotes_count = sum(
                book.remaining_quote_count
                for book in self.collection.books
                if self._book_matches_filters(book, chosen_folder, chosen_author)
            )
        else:
            book = self.collection.get_book_by_title(selected_book)
            if book:
                quotes_count = (
                    book.total_quotes
                    if use_book_total
                    else book.remaining_quote_count
                )
            else:
                quotes_count = 0

        self.set_quotes_counter(quotes_count)

    def set_quotes_counter(self, value: int | str) -> None:
        self.quotes_remaining_var.set(str(value))

    def delay_source_enabled(self) -> bool:
        return self.delay_source_toggle.get()

    def schedule(self, ms: int, callback) -> str:
        return self.after(ms, callback)

    def cancel_timer(self, timer: object) -> None:
        if isinstance(timer, str):
            self.after_cancel(timer)

    def scroll_to_top(self) -> None:
        self.text_output.see("1.0")

    def scroll_to_bottom(self) -> None:
        self.text_output.see("end")

    def get_collection_books(self) -> list[Book]:
        # provide a copy of the original list
        return list(self.collection.books)

    def get_filtered_books(self) -> list[str]:
        return self.filtered_books

    def get_selected_book_title(self) -> str:
        return self.filters.selected_book

    def get_book_by_title(self, title: str) -> Book | None:
        return self.collection.get_book_by_title(title)

#=================================================
# MAIN
#=================================================
def main() -> None:
    print("mini-gui is running...")
    The_Collection = BookCollection()
    error = The_Collection.build_the_collection()
    window = MainWindow(The_Collection)
    if error:
        window.log(f"Error reading JSON file: {error}\n")
    else:
        for warning in The_Collection.warnings:
            window.log(f"Warning: {warning}\n")

        window.log(
            f"This collection has {window.stats.total_quotes_count}"
            f" quotes from {len(window.filtered_books)} books.\n\n"
        )
    window.mainloop()

if __name__ == "__main__":
    main()
