import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from Database.database import (DATABASE_PATH, get_expenses, add_expense, update_expense, deactivate_expense,
                               delete_expense)


class ExpensesFrame(ctk.CTkFrame):
    def __init__(self, parent, account_id=None, db_path=DATABASE_PATH, **kwargs):
        super().__init__(parent, **kwargs)

        self.account_id = account_id
        self.db_path = db_path

        self.expenses = {}
        self.expense_widgets = {}

        self.currently_editing_expense_id = None

        self.sort_by = "Name"
        self.sort_ascending = True
        self.search_query = ""
        self.add_expenses_visible = True

        self.create_overview_frame()
        self.create_add_expense_frame()
        self.create_expenses_list_frame()

        self.load_expenses()

        self.grid_rowconfigure((0, 1), weight=0)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # region Overview
    def create_overview_frame(self):
        self.overview_frame = ctk.CTkFrame(self, corner_radius=20)
        self.overview_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.overview_frame.grid_columnconfigure((0, 1), weight=1)

        self.overview_label = ctk.CTkLabel(self.overview_frame, text="Reoccurring Expenses Overview",
                                           font=ctk.CTkFont(size=22, weight="bold"))
        self.overview_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 15))

        self.monthly_expenses_label = ctk.CTkLabel(self.overview_frame, text="Monthly Expenses: 0.00",
                                                   font=ctk.CTkFont(size=18, weight="bold"))
        self.monthly_expenses_label.grid(row=1, column=0, padx=20, pady=(5, 20))

        self.yearly_expenses_label = ctk.CTkLabel(self.overview_frame, text="Yearly Expenses: 0.00",
                                                  font=ctk.CTkFont(size=18, weight="bold"))
        self.yearly_expenses_label.grid(row=1, column=1, padx=20, pady=(5, 20))

    # region Adding
    def create_add_expense_frame(self):
        self.add_expense_frame = ctk.CTkFrame(self, corner_radius=20)
        self.add_expense_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        self.add_expense_frame.grid_columnconfigure((1, 2, 3, 4), weight=0)
        self.add_expense_frame.grid_columnconfigure((0, 5, 6), weight=1)

        self.add_expense_label = ctk.CTkLabel(self.add_expense_frame, text="Add New Expense:",
                                              font=ctk.CTkFont(size=20, weight="bold"))
        self.add_expense_label.grid(row=0, column=0, columnspan=7, padx=(15, 10), pady=(20, 10))

        self.toggle_add_expense_button = ctk.CTkButton(self.add_expense_frame, text="-", width=30, height=30,
                                                       corner_radius=25, font=ctk.CTkFont(size=20, weight="bold"),
                                                       fg_color="transparent", border_color="darkgrey",
                                                       hover_color="grey", border_width=1,
                                                       command=self.toggle_add_expense_frame_visible)
        self.toggle_add_expense_button.grid(row=0, column=7, padx=15, pady=10, sticky="e")

        self.new_expense_name_entry = ctk.CTkEntry(self.add_expense_frame, placeholder_text="Expense name", width=200,
                                                   height=35, corner_radius=50)
        self.new_expense_name_entry.grid(row=1, column=1, padx=5, pady=10)
        self.new_expense_amount_entry = ctk.CTkEntry(self.add_expense_frame, placeholder_text="Amount", width=200,
                                                     height=35, corner_radius=50)
        self.new_expense_amount_entry.grid(row=1, column=2, padx=5, pady=10)
        self.new_expense_period_option = ctk.CTkOptionMenu(self.add_expense_frame,
                                                           values=["Daily", "Weekly", "Bi-weekly", "Monthly",
                                                                   "Bi-monthly", "Quarterly", "Quarterly", "Yearly"],
                                                           width=100, height=35, corner_radius=50, anchor="e")
        self.new_expense_period_option.set("Monthly")
        self.new_expense_period_option.grid(row=1, column=3, padx=5, pady=10)
        self.new_expense_tracked_checkbox = ctk.CTkCheckBox(self.add_expense_frame, text="Track Expense")
        self.new_expense_tracked_checkbox.grid(row=1, column=4, padx=10, pady=10)
        self.separator_label = ctk.CTkLabel(self.add_expense_frame, text="|", font=ctk.CTkFont(size=20, weight="bold"))
        self.separator_label.grid(row=1, column=5, padx=0, pady=(5, 15))
        self.confirm_expense_button = ctk.CTkButton(self.add_expense_frame, text="Confirm", fg_color="Green",
                                                    hover_color="darkgreen", corner_radius=50, width=50, height=35)
        self.confirm_expense_button.grid(row=1, column=6, padx=0, pady=(5, 15), sticky="w")

    # region List
    def create_expenses_list_frame(self):
        self.expenses_list_frame = ctk.CTkFrame(self, corner_radius=50)
        self.expenses_list_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)

        self.expenses_list_frame.grid_columnconfigure(0, weight=1)
        self.expenses_list_frame.grid_rowconfigure(2, weight=1)

        # region Toolbar
        self.expenses_toolbar_frame = ctk.CTkFrame(self.expenses_list_frame, corner_radius=50, fg_color="transparent")
        self.expenses_toolbar_frame.grid(row=0, column=0, sticky="ew", padx=(20, 20), pady=10)

        self.expenses_toolbar_frame.grid_columnconfigure((0, 4), weight=1)

        self.expense_search_entry = ctk.CTkEntry(self.expenses_toolbar_frame, placeholder_text="Search expense...",
                                                 width=300, height=35, corner_radius=50)
        self.expense_search_entry.grid(row=0, column=1, padx=5, sticky="ew")

        self.expense_sort_options = ctk.CTkOptionMenu(self.expenses_toolbar_frame,
                                                      values=["Name", "Cost", "Period", "Tracked"], width=100,
                                                      height=35, corner_radius=50)
        self.expense_sort_options.set("Name")
        self.expense_sort_options.grid(row=0, column=2, padx=5)

        self.expense_sort_direction_button = ctk.CTkButton(self.expenses_toolbar_frame, text="Ascending ↑",
                                                           width=120, height=35, corner_radius=50)
        self.expense_sort_direction_button.grid(row=0, column=3, padx=5)

        # region List headers
        self.expenses_header_frame = ctk.CTkFrame(self.expenses_list_frame, corner_radius=50, fg_color="transparent")
        self.expenses_header_frame.grid(row=1, column=0, sticky="ew", padx=10)

        columns = {
            0: ("Name", 3),
            1: ("Cost", 2),
            2: ("Period", 2),
            3: ("Tracked", 1),
            4: ("Edit", 1),
            5: ("Remove", 1)
        }

        for column, (text, weight) in columns.items():
            self.expenses_header_frame.grid_columnconfigure(column, weight=weight)

            label = ctk.CTkLabel(self.expenses_header_frame, text=text, font=ctk.CTkFont(size=16, weight="bold"))
            label.grid(row=0, column=column, sticky="ew", padx=5, pady=10)

        # region List entries
        self.expenses_scrollable_frame = ctk.CTkScrollableFrame(self.expenses_list_frame, corner_radius=50,
                                                                fg_color="transparent")
        self.expenses_scrollable_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(5, 20))

        for column, (_, weight) in columns.items():
            self.expenses_scrollable_frame.grid_columnconfigure(column, weight=weight)

    def load_expenses(self):
        pass

    def add_new_expense(self):
        pass

    def edit_expense(self, expense_id):
        pass

    def save_modified_expense(self):
        pass

    def cancel_editing(self):
        pass

    def deactivate_expense(self):
        pass

    def remove_expense(self):
        pass

    def filter_expenses(self):
        pass

    def sort_expenses(self, expenses):
        pass

    def toggle_sort_direction(self):
        pass

    def toggle_add_expense_frame_visible(self):
        if self.add_expenses_visible:
            self.new_expense_name_entry.grid_remove()
            self.new_expense_amount_entry.grid_remove()
            self.new_expense_period_option.grid_remove()
            self.new_expense_tracked_checkbox.grid_remove()
            self.separator_label.grid_remove()
            self.confirm_expense_button.grid_remove()

            self.toggle_add_expense_button.configure(text="+")
            self.add_expenses_visible = False

        else:
            self.new_expense_name_entry.grid()
            self.new_expense_amount_entry.grid()
            self.new_expense_period_option.grid()
            self.new_expense_tracked_checkbox.grid()
            self.separator_label.grid()
            self.confirm_expense_button.grid()

            self.toggle_add_expense_button.configure(text="−")
            self.add_expenses_visible = True

    def update_summary(self):
        pass

    def clear_expense_list(self):
        pass
