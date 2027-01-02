import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from datetime import date, datetime

from Database.database import (DATABASE_PATH, get_expenses, get_expense_paid_dates, get_last_expense_payment_date,
                               get_last_expense_payment_dates, set_expense_reference_date)
from Utils.payment_schedule import get_expense_schedule_status
from Widgets.ctk_date_picker import CTkDatePicker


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
        self.expenses = {}

        if self.account_id is None:
            self.refresh_expense_list()
            return

        expenses = get_expenses(self.account_id, db_path=self.db_path, active_only=False)

        last_payment_dates = get_last_expense_payment_dates(self.account_id, db_path=self.db_path)

        for expense in expenses:
            if not expense["is_tracked"]:
                continue

            expense_data = dict(expense)

            expense_data["last_payment_date"] = last_payment_dates.get(expense_data["id"])

            reference_date = expense_data["reference_date"]

            if reference_date is not None:
                reference_date = date.fromisoformat(reference_date)

            expense_data["reference_date"] = reference_date

            paid_scheduled_dates = get_expense_paid_dates(self.account_id, expense_data["id"], db_path=self.db_path)

            schedule_status = get_expense_schedule_status(reference_date, expense_data["period"], paid_scheduled_dates)

            expense_data["schedule_status"] = schedule_status

            self.expenses[expense["id"]] = expense_data

        self.refresh_expense_list()

    def refresh_expense_list(self):
        for widget in self.upcoming_list_frame.winfo_children():
            widget.destroy()

        for widget in self.recently_paid_list_frame.winfo_children():
            widget.destroy()

        for widget in self.overdue_list_frame.winfo_children():
            widget.destroy()

        upcoming_expenses = []
        recently_paid_expenses = []
        overdue_expenses = []

        for expense in self.expenses.values():
            status = expense["schedule_status"]["status"]

            if status == "upcoming":
                upcoming_expenses.append(expense)
            elif status == "recently_paid":
                recently_paid_expenses.append(expense)
            elif status == "overdue":
                overdue_expenses.append(expense)
            elif status == "not_initialized":
                recently_paid_expenses.append(expense)

        upcoming_expenses.sort(key=lambda expense: expense["schedule_status"]["days_remaining"])

        recently_paid_expenses.sort(
            key=lambda expense: (
                0 if expense["schedule_status"]["status"] == "not_initialized"
                else 2 if not expense["is_active"]
                else 1,
                -self.expense["last_payment_date"].toordinal()
                if expense["schedule_status"]["status"] != "not_initialized"
                else 0
            )
        )

        overdue_expenses.sort(key=lambda expense: max(
            occurrence["days_overdue"] for occurrence in expense["schedule_status"]["overdue_occurrences"]),
                              reverse=True)

        for row, expense in enumerate(upcoming_expenses):
            card = self.create_expense_card(self.upcoming_list_frame, expense, "upcoming")
            card.grid(row=row, column=0, padx=(5, 10), pady=5, sticky="ew")

        for row, expense in enumerate(recently_paid_expenses):
            status = expense["schedule_status"]["status"]

            card = self.create_expense_card(self.recently_paid_list_frame, expense, status)
            card.grid(row=row, column=0, padx=(5, 10), pady=5, sticky="ew")

        for row, expense in enumerate(overdue_expenses):
            card = self.create_expense_card(self.overdue_list_frame, expense, "overdue")
            card.grid(row=row, column=0, padx=(5, 10), pady=5, sticky="ew")

        self.due_soon_label.configure(
            text=f"Due soon: {sum(1 for expense in upcoming_expenses if expense['schedule_status']['is_due_soon'])}")

        self.overdue_label.configure(text=f"Overdue: {len(overdue_expenses)}")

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

        is_inactive = not expense["is_active"]
        if is_inactive:
            card_frame.configure(fg_color=("gray85", "gray20"), border_color=("gray70", "gray35"))
            expense_name_label.configure(text_color=("gray10", "gray90"))

        if status in ("upcoming", "overdue"):
            card_frame.columnconfigure((0, 1), weight=1, uniform="values")

            if status == "upcoming":
                timing_value = f'{expense["schedule_status"]["days_remaining"]} days'
                timing_description = f"Next payment in"
            else:
                timing_value = f'{max(occurrence["days_overdue"] for occurrence in expense["schedule_status"]["overdue_occurrences"])} days'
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
        self.reference_date_window = ctk.CTkToplevel(self)
        self.reference_date_window.title("Set initial date")

        self.reference_date_window.update_idletasks()
        window_width = 450
        window_height = 220
        parent = self.winfo_toplevel()

        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        x = parent_x + (parent_width - window_width) // 2
        y = parent_y + (parent_height - window_height) // 2
        self.reference_date_window.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.reference_date_window.resizable(False, False)

        self.reference_date_window.transient(self.winfo_toplevel())
        self.reference_date_window.grab_set()

        self.reference_date_window.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(self.reference_date_window, text="Set the next scheduled payment date",
                                   font=ctk.CTkFont(size=16, weight="bold"))
        title_label.grid(row=0, column=0, padx=15, pady=(15, 5))

        self.reference_date_datepicker = CTkDatePicker(self.reference_date_window)
        self.reference_date_datepicker.set_date_format("%Y-%m-%d")
        self.reference_date_datepicker.date_entry.configure(placeholder_text="YYYY-MM-DD")
        self.reference_date_datepicker.on_date_selected = self.validate_reference_date
        self.reference_date_datepicker.grid(row=1, column=0, padx=15, pady=10)

        self.reference_date_error_label = ctk.CTkLabel(self.reference_date_window, text="", text_color="red")
        self.reference_date_error_label.grid(row=2, column=0, padx=15, pady=2)

        button_frame = ctk.CTkFrame(self.reference_date_window, fg_color="transparent")
        button_frame.grid(row=3, column=0, padx=15, pady=10, sticky="es")

        self.reference_date_confirm_button = ctk.CTkButton(button_frame, text="Confirm", fg_color="green",
                                                           hover_color="darkgreen", state="disabled",
                                                           command=lambda: self.confirm_reference_date(expense_id))
        self.reference_date_confirm_button.grid(row=0, column=0, padx=5)

        self.cancel_button = ctk.CTkButton(button_frame, text="Cancel", fg_color="red", hover_color="darkred",
                                           command=self.reference_date_window.destroy)
        self.cancel_button.grid(row=0, column=1, padx=5)

        self.reference_date_datepicker.date_entry.bind("<KeyRelease>", lambda event: self.validate_reference_date())

    def validate_reference_date(self):
        date_text = self.reference_date_datepicker.get_date()

        if not date_text:
            self.reference_date_error_label.configure(text="")
            self.reference_date_confirm_button.configure(state="disabled")
            return False

        try:
            selected_date = datetime.strptime(date_text, "%Y-%m-%d").date()

            if selected_date < date.today():
                raise ValueError

        except ValueError:
            self.reference_date_datepicker.date_entry.configure(border_color="red")
            self.reference_date_error_label.configure(
                text="Date must be in YYYY-MM-DD format and be today or in the future")
            self.reference_date_confirm_button.configure(state="disabled")
            return False

        self.reference_date_datepicker.date_entry.configure(
            border_color=ctk.ThemeManager.theme["CTkEntry"]["border_color"])
        self.reference_date_error_label.configure(text="")
        self.reference_date_confirm_button.configure(state="normal")

        return True

    def confirm_reference_date(self, expense_id):
        if not self.validate_reference_date():
            return

        try:
            selected_date = datetime.strptime(self.reference_date_datepicker.get_date(), "%Y-%m-%d").date()
        except ValueError:
            self.validate_reference_date()
            return

        success = set_expense_reference_date(self.account_id, expense_id, selected_date, db_path=self.db_path)

        if not success:
            CTkMessagebox(title="Error", message="Could not update the expense reference date", icon="Cancel")
            return

        self.reference_date_window.destroy()
        self.load_expenses()

    def confirm_payment(self, expense_id):
        pass

    def open_payment_history(self, expense_id):
        pass

    # region Helper functions
    def refresh(self):
        self.load_expenses()
