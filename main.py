import tkinter as tk
from tkinter import messagebox

from database.setup import initialize, alter_demo_schema, seed_demo_data


if __name__ == "__main__":
    try:
        password = initialize()
        alter_demo_schema()
        seed_demo_data()
        from ui.app import App
        app = App()
        app.mainloop()
    except Exception as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Nexus ERP could not start",
            f"The application encountered an error:\n\n{error}",
            parent=root,
        )
        root.destroy()
