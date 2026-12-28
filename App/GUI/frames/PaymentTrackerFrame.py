import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from Database.database import (DATABASE_PATH, get_expenses)


class PaymentTrackerFrame(ctk.CTkFrame):
    def __init__(self, parent, account_id=None, db_path=DATABASE_PATH, **kwargs):
        super().__init__(parent, **kwargs)

        self.account_id = account_id
        self.db_path = db_path

        self.expenses = {}

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.columnconfigure((0, 1, 2), weight=1, uniform="sections")

        self.create_summary_frame()
        self.create_upcoming_frame()
        self.create_recently_paid_frame()
        self.create_overdue_frame()

        self.load_expenses()

    # region Summary frame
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

    # region Main 3 frames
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

        self.overdue_frame_label = ctk.CTkLabel(self.overdue_frame_title_frame, text="Overdue",
                                          font=ctk.CTkFont(size=16, weight="bold"))
        self.overdue_frame_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.overdue_list_frame = ctk.CTkScrollableFrame(self.overdue_frame, corner_radius=20)
        self.overdue_list_frame.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.overdue_list_frame.grid_columnconfigure(0, weight=1)

    # region Expenses cards initialization
    def load_expenses(self):
        if self.account_id is None:
            self.expenses = {}
        else:
            expenses = get_expenses(self.account_id, db_path=self.db_path)

            self.expenses = {expense["id"]: expense for expense in expenses if expense["is_tracked"]}

        self.refresh_expense_list()

    def refresh_expense_list(self):
        for widget in self.upcoming_list_frame.winfo_children():
            widget.destroy()

        for widget in self.recently_paid_list_frame.winfo_children():
            widget.destroy()

        for widget in self.overdue_list_frame.winfo_children():
            widget.destroy()

        sorted_expenses = sorted(self.expenses.values(), key=lambda expense: expense["name"].lower())

        for row, expense in enumerate(sorted_expenses):
            card = self.create_expense_card(self.recently_paid_list_frame, expense, "not_initialized")
            card.grid(row=row, column=0, padx=(5, 10), pady=5, sticky="ew")

        self.due_soon_label.configure(text="Due soon: 0")
        self.overdue_label.configure(text="Overdue: 0")

    def create_card_value(self, parent, value, description, column):
        value_label = ctk.CTkLabel(parent, text=value, font=ctk.CTkFont(size=13, weight="bold"))
        value_label.grid(row=1, column=column, padx=5, pady=(5, 0), sticky="nsew")

        description_label = ctk.CTkLabel(parent, text=description, font=ctk.CTkFont(size=11), text_color="gray")
        description_label.grid(row=2, column=column, padx=5, pady=(0, 5), sticky="nsew")

    def create_expense_card(self, parent, expense, status):
        card_frame = ctk.CTkFrame(parent, corner_radius=12, border_width=1)
        card_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="values")

        expense_name_label = ctk.CTkLabel(card_frame, text=expense["name"], font=ctk.CTkFont(size=15, weight="bold"))
        expense_name_label.grid(row=0, column=0, columnspan=3, padx=10, pady=5, sticky="w")

        if status in ("upcoming", "overdue"):
            card_frame.columnconfigure((0, 1), weight=1, uniform="values")

            if status == "upcoming":
                timing_value = f'{expense["days_remaining"]} days'
                timing_description = f"Next payment in"
            else:
                timing_value = f'{expense["days_overdue"]} days'
                timing_description = f"Overdue by"

            self.create_card_value(card_frame, f'{expense["amount"]:.2f} PLN',
                                   "Expected amount", 0)
            self.create_card_value(card_frame, timing_value, timing_description, 1)

            confirm_button = ctk.CTkButton(card_frame, text="Confirm",
                                           command=lambda: self.confirm_payment(expense["id"]))
            confirm_button.grid(row=3, column=0, columnspan=2, padx=10, pady=(5, 10), sticky="ew")

        elif status == "recently_paid":
            card_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="values")

            self.create_card_value(card_frame, f'{expense["amount"]:.2f} PLN',
                                   "Expected amount", 0)

            self.create_card_value(card_frame, expense["last_payment_date"], "Last payment", 1)

            self.create_card_value(card_frame, expense["next_due_date"], "Next due date", 2)

            history_button = ctk.CTkButton(card_frame, text="View payment history",
                                           command=lambda: self.open_payment_history(expense["id"]))
            history_button.grid(row=3, column=0, columnspan=3, padx=10, pady=(5, 10), sticky="ew")

        elif status == "not_initialized":
            card_frame.grid_columnconfigure(0, weight=1)

            reference_date_button = ctk.CTkButton(
                card_frame, text="Set initial date", command=lambda: self.set_reference_date(expense["id"]))
            reference_date_button.grid(row=1, column=0, columnspan=3, padx=10, pady=(5, 10), sticky="ew")

        else:
            raise ValueError(f"Unknown expense card status: {status}")

        return card_frame

    # region Cards methods
    def set_reference_date(self, expense_id):
        pass

    def confirm_payment(self, expense_id):
        pass

    def open_payment_history(self, expense_id):
        pass

    # region Helper functions
    def refresh(self):
        self.load_expenses()
