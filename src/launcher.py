#=================================================
# IMPORT
#=================================================
import importlib
import os
import subprocess
import sys
import tkinter as tk

from book_collection import BookCollection
from markdown_export import export_to_markdown
from tkinter import filedialog, messagebox, ttk

#=================================================
# CONSTANTS
#=================================================
# button text -> module name (file name without .py)
APPS = {
    "mini-gui": "mini-gui",
    "Full GUI": "readera-collection-gui",
}
MAX_PATH_CHARS = 40
LAUNCHER_PATH = os.path.abspath(__file__)

#=================================================
# start window
#=================================================
def choose_app() -> str | None:
    """
    Show the welcome window, return the chosen module name (or None if closed).
    """
    choice: str | None = None

    root = tk.Tk()
    root.title("The Collection")
    root.resizable(False, False)

    def select(name: str) -> None:
        nonlocal choice
        choice = name
        root.destroy()

    def update_folder_label() -> None:
        if os.path.exists("docs_1.json"):
            folder = os.getcwd()
            # keep the end of long paths, so the text always fits in one line
            if len(folder) > MAX_PATH_CHARS:
                folder = "..." + folder[-(MAX_PATH_CHARS - 3):]
            folder_label.configure(text=f"Folder: {folder}")
        else:
            folder_label.configure(text="docs_1.json not found here")

    def browse() -> None:
        folder = filedialog.askdirectory(
            parent=root,
            title="Choose the folder of docs_1.json",
            initialdir=os.getcwd()
        )
        # empty if canceled
        if folder:
            # the json files are loaded from the current folder
            os.chdir(folder)
            update_folder_label()

    def export_quotes() -> None:
        collection = BookCollection()
        error = collection.build_the_collection()
        if error:
            messagebox.showerror("The Collection", f"Could not load the books:\n{error}", parent=root)
            return

        target = filedialog.askdirectory(
            parent=root,
            title="Where to save the Markdown files?"
        )
        # empty if canceled
        if not target:
            return

        try:
            folder, books, quotes = export_to_markdown(collection.books, target)
        except OSError as os_error:
            messagebox.showerror("The Collection", f"Could not save the files:\n{os_error}", parent=root)
            return

        if books:
            message = f"{books} books, {quotes} quotes exported to:\n{folder}"
        else:
            message = "There are no quotes to export."
        messagebox.showinfo("The Collection", message, parent=root)

    frame = ttk.Frame(root, padding=30)
    frame.pack()

    ttk.Label(
        frame,
        text="Welcome to The Collection",
        font=("Consolas", 14)
    ).grid(row=0, column=0, columnspan=len(APPS), pady=(0, 20))

    for column, (text, module_name) in enumerate(APPS.items()):
        ttk.Button(
            frame,
            text=text,
            width=16,
            command=lambda name=module_name: select(name)
        ).grid(row=1, column=column, padx=8, ipady=8)

    folder_label = ttk.Label(frame, width=MAX_PATH_CHARS + 8, anchor="center")
    folder_label.grid(row=2, column=0, columnspan=len(APPS), pady=(20, 8))
    ttk.Button(
        frame,
        text="Choose the folder of docs_1.json...",
        command=browse
    ).grid(row=3, column=0, columnspan=len(APPS), ipadx=10, ipady=4)
    ttk.Button(
        frame,
        text="Export quotes to Markdown...",
        command=export_quotes
    ).grid(row=4, column=0, columnspan=len(APPS), pady=(8, 0), ipadx=10, ipady=4)
    update_folder_label()

    # center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
    y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
    root.geometry(f"+{x}+{y}")

    root.mainloop()
    return choice

#=================================================
# start the chosen GUI
#=================================================
def run_app(module_name: str) -> None:
    """
    Load the module and start its GUI in this process.
    """
    try:
        app = importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        messagebox.showerror("The Collection", f"Missing module: {error.name}")
        return

    app.main()

def start_app_process(module_name: str) -> None:
    """
    Start this launcher again with the module name, so the GUI gets its own
    process (a second Tk window in the same process may lose its icon).
    """
    if getattr(sys, "frozen", False):
        command = [sys.executable, module_name]
    else:
        command = [sys.executable, LAUNCHER_PATH, module_name]

    # wait for the GUI to close, the exe needs its unpacked files until then
    subprocess.run(command)

#=================================================
# MAIN
#=================================================
def main() -> None:
    # own taskbar icon on Windows, instead of the Python one
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("readera.collection")

    # started by start_app_process(), the current folder is already set
    if len(sys.argv) > 1 and sys.argv[1] in APPS.values():
        run_app(sys.argv[1])
        return

    # when running as an exe, look for the json files next to it
    if getattr(sys, "frozen", False):
        os.chdir(os.path.dirname(sys.executable))

    module_name = choose_app()
    if module_name is not None:
        start_app_process(module_name)


if __name__ == "__main__":
    main()
