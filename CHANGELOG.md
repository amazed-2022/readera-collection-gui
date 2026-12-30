# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

## [3.1.0] – 2026-12
#### Added
- Export quotes to Markdown from the launcher, one file per book (e.g. for Obsidian or Joplin)

---

## [3.0.0] – 2026-12
#### Added
- Windows `.exe` (no Python needed)
- Launcher to choose the backup folder and start the mini or full GUI
- Sample collection for trying the app
- Handling for missing folder data, books are left unassigned when the folders backup is unavailable
- GUI warnings for non-critical collection issues
- "Reading now" and "Read duration" search terms to list books like CLI (`mini-gui`)
- Timer tracking and cancellation for "Print every quote" to ensure safe reset and cleanup

#### Changed
- Updated JSON handling to support the new format used by ReadEra backup files  
  (book data and folder data are now stored in separate JSON files)

#### Fixed
- Prevent crash on missing author, read time or modified time
- Load all books when the backup is split into several files (`docs_2.json`, etc.)
- Several small bug fixes

#### Breaking Changes
- ReadEra export must now include `docs_1.json`; `colls.json` is needed for folder data

---

## [2.3.0] – 2026-08
#### Added
- Interactive book list view with Goodreads links via logo left-click
- Translate selected text via Google Translate using right-click

#### Fixed
- Fixed quote search not including short quotes
  
---

## [2.2.0] – 2026-07
#### Added
- Search field for `mini-gui`
- Introduced `QuoteManager` to separate quote printing logic from UI
- Introduced `FilterPanel` for `mini-gui` to encapsulate dropdown UI logic and search field
- Introduced `Statistics`, `WordStatistics` and `StatisticsReporter` to centralize computation and functions
- `collection-cli` with functionality comparable to the PySide6 version (CLI replacement for GUI)
- Easter-egg report for `mini-gui`
  
#### Changed
- Refactored quote printing logic into `QuoteManager` and removed direct UI/timer coupling
- Replaced direct `after/after_cancel` usage with abstracted scheduling API
- Moved statistical aggregation logic from GUI into `Statistics` and `WordStatistics` dataclasses
- Every quote print now selects a random book when no specific book is selected

---

## [2.1.0] – 2026-05
#### Added
- Quotes remaining counter to the header in `mini-gui`

#### Changed
- Removed global state and moved collection responsibility into `BookCollection`

---

## [2.0.0] – 2026-05
#### Added
- **mini-gui**
  - Uses built-in `tkinter` for a lightweight interface
  - Reduced functionality compared to the full version
  - Provides only basic navigation buttons

#### Changed
- Switched GUI framework from `wxPython` to `PySide6`
- Output is now a `QStackedWidget` (stacked view for multiple pages)
- Book lists are now table-based, allowing sortable rows
- Added font size and line spacing adjustment settings for improved readability
- Search results now highlight matching terms in **bold** for better visibility

---

## [1.1.0] – 2026-01
#### Added
- `is_read` property to `Book` for clearer read-status tracking
- Default read date as a configurable constant
- `constants_loader.py` to support local constants configuration

#### Changed
- Handles Zero Width Space characters in book titles during collection build
- Renamed variables to avoid date/timestamp confusion
- Improved internal variable naming consistency

#### Fixed
- Statistics printing issue
- Reset function issue

---

## [1.0.0] – 2026-01
#### Added
- Initial stable release
- Random quote printing (all quotes, by author, by folder)
- Book-based quote export
- Statistics and Search function
