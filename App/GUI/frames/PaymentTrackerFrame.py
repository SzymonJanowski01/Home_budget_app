import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from Database.database import (DATABASE_PATH)


class PaymentTrackerFrame(ctk.CTkFrame):
    def __init__(self, parent, account_id=None, db_path=DATABASE_PATH, **kwargs):
        super().__init__(parent, **kwargs)