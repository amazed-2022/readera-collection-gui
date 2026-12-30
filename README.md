# 📚 readera-collection-gui

An unofficial Python tool for loading and exploring books and quotations from ReadEra backup files.

<p align="center">
  <img src="https://github.com/user-attachments/assets/72c7aa5d-36bb-44f4-992a-c021aef16909" width="500" alt="ReadEra Collection Mini GUI" />
</p>

<p align="center">
  <a href="#introduction">Introduction</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#installation">Installation</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#usage">Usage</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#mini-gui">mini-gui</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="#full-gui">Full-GUI</a>
</p>

<hr>

<p>
  <strong>Current version:</strong> v3.1.0<br>
  <strong>License:</strong> GNU GPL v3.0<br>
  <strong>Author:</strong> amazed<br>
  <strong>Version history:</strong> <a href="CHANGELOG.md">CHANGELOG</a>
</p>

<p>
  <strong>Full-GUI Dependencies:</strong> PySide6<br>
  Website: <a href="https://www.qt.io/qt-for-python">Qt for Python</a><br>
  License: LGPL v3.0
</p>

<hr>

## Introduction
This project is not affiliated with, endorsed by, or connected to ReadEra or its developers. This tool exists solely to help users work with their own exported data outside the app.

**ReadEra is an excellent Android reading application.
If you enjoy using it, please consider supporting the developers by purchasing the Premium version of the official app.**

---
## Installation

### 1. Export your data
1. **Create a backup file** in the ReadEra app (Settings → Backup & Restore)
2. **Transfer backup file to your PC** (Google Drive, Gmail, etc.)
3. **Extract the `.bak` file into a folder**  
   (it is a ZIP file: rename it to `.zip`, or open it with a tool like 7-Zip)  
   `docs_1.json` is required, keep `docs_2.json`, etc. too if there are any. `colls.json` is needed for folders. Other files can be deleted.

**Just want to try it?** Use the two `json` files from the [`sample`](src/sample) folder instead of your own backup.

### 2. Start the app
Choose **one** of the two options below.

### Option A: Windows `.exe` (no Python needed)
1. **Download** `readera-collection.exe` from the [latest release](../../releases/latest)
2. **Run it** and choose the folder of `docs_1.json`  
   (not needed if the `.exe` is in the same folder)
3. **Select** _mini-gui_ or _Full GUI_, or export your quotes to Markdown

<img width="357" alt="Launcher window" src="https://github.com/user-attachments/assets/9c720f96-3178-42d6-8273-0dddd60c8f4c" />


Windows may show a warning because the file is not signed. Click _More info → Run anyway_ to start it.  
The `.exe` uses the default settings and does not include the command line version.

### Option B: Python
1. **Install Python 3.10 or newer**
2. **Install PySide6** (only required for the full GUI): `pip install PySide6`
3. **Place the project Python files** (from the `src` folder) in the same folder as the exported `json` files  
   (not needed with `launcher.py`, where you can choose the folder)
4. **Customize settings** (optional): copy `constants.py` to `constants_local.py` and edit the copy
5. **Run one of the following:**
    - `launcher.py` (start window to choose a GUI or export quotes)
    - `mini-gui.py` (lightweight Tkinter version)
    - `readera-collection-gui.py` (full version)
    - `collection-cli.py` (command line version, Windows only)

  
## Usage

For the best experience with any of the available tools, the following should be ensured:
- Books should have **consistent, readable filenames**, e.g.:  
 `Example Author - Example Title.epub`
- In the ReadEra app, books should be organized into **Collections** (which are basically folders), e.g. novels, sci-fi, etc.
- After finishing a book, it should be **marked as "Have read"** in the ReadEra app
- Books should include an **Author** in the _About Document_ page within the ReadEra app
  
  <img width="511" height="193" alt="Author field in ReadEra" src="https://github.com/user-attachments/assets/d945ae8d-08a1-4ea7-acf7-fc10dbcbf1fc" />
- Books should include a text-based **Review** in the _About Document_ page, containing the following data **separated by semicolons**:  
  `publish year`;`rating`;`ratings count`;

  <img width="496" height="158" alt="Example review in ReadEra" src="https://github.com/user-attachments/assets/265f1679-7e73-4a65-b8bc-48492c609600" />

  - `ratings count` is in thousands, with `k` as the decimal point (`104k1` = 104,100 ratings)
  - Optional: add `cep:350` at the end to set the last content page (used for calculating pages per day)
  
  ([goodreads](https://www.goodreads.com/) can be used for info)

## User Interfaces
### mini-gui
Designed for quick, distraction-free usage.
- Built with `Tkinter` (standard library, no external dependencies)
- Lightweight version of the full application
- Supports folder and author-based filtering
- Shows remaining quotes counter in the header
- Provides basic functionality only:  
  - Random quote
  - Delay source (checkbutton)
  - Print every quote from a selected book
  - Search
  - Clear output
  - Reset state
- Some features are left for the curious to discover, so feel free to click around 🥚

<p align="center">
<img width="640" alt="mini-gui window" src="https://github.com/user-attachments/assets/72c7aa5d-36bb-44f4-992a-c021aef16909" />
</p>


### full-gui
Designed for full exploration and analysis.
- Full-featured GUI built with `PySide6`
- Print quotes of any length or only short quotes using corresponding buttons  
  (Use "delay source" toggle button to delay author display for each quote)
- Print all quotes from a selected book
- View quote distribution for a book (length/page mapping)
- View statistics
- Search within quote text
- Display book lists (all books, reading now, finished, read duration), sortable by column

<p align="center">
<img width="800" alt="Full GUI window" src="https://github.com/user-attachments/assets/7eaa9cef-f822-4603-b012-b60aa07a4d90" />
</p>


## Markdown export
Save your quotes as Markdown files, e.g. for Obsidian or Joplin.
- Click _Export quotes to Markdown..._ in the launcher and choose where to save them
- Creates one file per book, with author, folder and page numbers
- Every export goes into a new folder, so earlier exports are never overwritten


## License
This project is licensed under the **GNU General Public License v3.0 (GPL-3.0)**.  
Copyright (C) amazed 2026.

This software is free to use, modify, and distribute under the terms of the GPL-3.0.  
You should have received a copy of the GNU General Public License along with this program.  
If not, see [GPL-3.0 License](https://www.gnu.org/licenses/gpl-3.0.html).
