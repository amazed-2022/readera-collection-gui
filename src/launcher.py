#=================================================
# IMPORT
#=================================================
import importlib
import os
import sys
import tkinter as tk

from tkinter import ttk, messagebox

#=================================================
# CONSTANTS
#=================================================
# button text -> module name (file name without .py)
APPS = {
    "Mini GUI": "mini-gui",
    "Full GUI": "readera-collection-gui",
}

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

    # center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
    y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
    root.geometry(f"+{x}+{y}")

    root.mainloop()
    return choice

#=================================================
# MAIN
#=================================================
def main() -> None:
    # when running as an exe, look for the json files next to it
    if getattr(sys, "frozen", False):
        os.chdir(os.path.dirname(sys.executable))

    module_name = choose_app()
    if module_name is None:
        return

    try:
        app = importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        messagebox.showerror("The Collection", f"Missing module: {error.name}")
        return

    app.main()


if __name__ == "__main__":
    main()
