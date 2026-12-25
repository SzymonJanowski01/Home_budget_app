import customtkinter as ctk

from GUI.LoginWindow import LoginWindow
from Database.database import DEV_DATABASE_PATH, DATABASE_PATH
from Database.dev_setup import prepare_development_database

TESTING = True

if __name__ == "__main__":
    root = ctk.CTk()

    root.title("Home Budget App")

    if TESTING:
        account_id = prepare_development_database()
        db_path = DEV_DATABASE_PATH
    else:
        account_id = None
        db_path = DATABASE_PATH

    width, height = 600, 500

    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)

    root.geometry(f"{width}x{height}+{x}+{y}")

    LoginWindow(
        root,
        testing=TESTING,
        account_id=account_id,
        db_path=db_path
    )

    root.mainloop()
