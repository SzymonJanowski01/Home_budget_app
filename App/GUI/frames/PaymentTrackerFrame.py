import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from Database.database import (DATABASE_PATH)


class PaymentTrackerFrame(ctk.CTkFrame):
    def __init__(self, parent, account_id=None, db_path=DATABASE_PATH, **kwargs):
        super().__init__(parent, **kwargs)

        self.account_id = account_id
        self.db_path = db_path

        self.expenses = {}

        self.create_summary_frame()
        self.create_upcoming_frame()
        self.create_recently_paid_frame()
        self.create_overdue_frame()

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.columnconfigure((0, 1, 2), weight=1, uniform="sections")

    def create_summary_frame(self):
        self.summary_frame = ctk.CTkFrame(self, corner_radius=20)
        self.summary_frame.grid(row=0, column=0, columnspan=3, padx=5, pady=5, sticky='ew')

        self.summary_frame.grid_columnconfigure((0, 1), weight=1)

        self.due_soon_label = ctk.CTkLabel(self.summary_frame, text="Due Soon: 0",
                                           font=ctk.CTkFont(size=30, weight="bold"))
        self.due_soon_label.grid(row=0, column=0, padx=10, pady=15)

        self.overdue_label = ctk.CTkLabel(self.summary_frame, text="Overdue: 0",
                                          font=ctk.CTkFont(size=30, weight="bold"))
        self.overdue_label.grid(row=0, column=1, padx=10, pady=15)

    def create_upcoming_frame(self):
        self.upcoming_frame = ctk.CTkFrame(self, corner_radius=20)
        self.upcoming_frame.grid(row=1, column=0, padx=(5, 5), pady=5, sticky="nsew")

        self.upcoming_frame.grid_columnconfigure(0, weight=1)
        self.upcoming_frame.grid_rowconfigure(0, weight=0)
        self.upcoming_frame.grid_rowconfigure(1, weight=1)

        self.upcoming_frame_title_frame = ctk.CTkFrame(self.upcoming_frame, corner_radius=20)
        self.upcoming_frame_title_frame.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="nsew")
        self.upcoming_frame_title_frame.grid_columnconfigure(0, weight=1)
        self.upcoming_frame_title_frame.grid_rowconfigure(0, weight=1)

        self.upcoming_label = ctk.CTkLabel(self.upcoming_frame_title_frame, text="Upcoming",
                                           font=ctk.CTkFont(size=16, weight="bold"))
        self.upcoming_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.upcoming_list_frame = ctk.CTkScrollableFrame(self.upcoming_frame, corner_radius=20)
        self.upcoming_list_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.upcoming_list_frame.grid_columnconfigure(0, weight=1)

    def create_recently_paid_frame(self):
        self.recently_paid_frame = ctk.CTkFrame(self, corner_radius=20)
        self.recently_paid_frame.grid(row=1, column=1, padx=10, pady=5, sticky="nsew")

        self.recently_paid_frame.grid_columnconfigure(0, weight=1)
        self.recently_paid_frame.grid_rowconfigure(0, weight=0)
        self.recently_paid_frame.grid_rowconfigure(1, weight=1)

        self.recently_frame_title_frame = ctk.CTkFrame(self.recently_paid_frame, corner_radius=20)
        self.recently_frame_title_frame.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="nsew")
        self.recently_frame_title_frame.grid_columnconfigure(0, weight=1)
        self.recently_frame_title_frame.grid_rowconfigure(0, weight=1)

        self.recently_paid_label = ctk.CTkLabel(self.recently_frame_title_frame, text="Recently paid",
                                                font=ctk.CTkFont(size=16, weight="bold"))
        self.recently_paid_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.recently_paid_list_frame = ctk.CTkScrollableFrame(self.recently_paid_frame, corner_radius=20)
        self.recently_paid_list_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.recently_paid_list_frame.grid_columnconfigure(0, weight=1)

    def create_overdue_frame(self):
        self.overdue_frame = ctk.CTkFrame(self, corner_radius=20)
        self.overdue_frame.grid(row=1, column=2, padx=(5, 5), pady=5, sticky="nsew")

        self.overdue_frame.grid_columnconfigure(0, weight=1)
        self.overdue_frame.grid_rowconfigure(0, weight=0)
        self.overdue_frame.grid_rowconfigure(1, weight=1)

        self.overdue_frame_title_frame = ctk.CTkFrame(self.overdue_frame, corner_radius=20)
        self.overdue_frame_title_frame.grid(row=0, column=0, padx=5, pady=(5, 0), sticky="nsew")
        self.overdue_frame_title_frame.grid_columnconfigure(0, weight=1)
        self.overdue_frame_title_frame.grid_rowconfigure(0, weight=1)

        self.overdue_label = ctk.CTkLabel(self.overdue_frame_title_frame, text="Overdue",font=ctk.CTkFont(size=16, weight="bold"))
        self.overdue_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.overdue_list_frame = ctk.CTkScrollableFrame(self.overdue_frame, corner_radius=20)
        self.overdue_list_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.overdue_list_frame.grid_columnconfigure(0, weight=1)
