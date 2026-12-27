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
        self.add_expense_label.grid(row=0, column=0, columnspan=7, padx=(15, 10), pady=(20, 15))

        self.toggle_add_expense_button = ctk.CTkButton(self.add_expense_frame, text="-", width=30, height=30,
                                                       corner_radius=25, font=ctk.CTkFont(size=20, weight="bold"),
                                                       fg_color="transparent", border_color="darkgrey",
                                                       hover_color="grey", border_width=1,
                                                       command=self.toggle_add_expense_frame_visible)
        self.toggle_add_expense_button.grid(row=0, column=7, padx=15, pady=10, sticky="e")

        self.new_expense_name_entry = ctk.CTkEntry(self.add_expense_frame, placeholder_text="Expense name", width=200,
                                                   height=35, corner_radius=50)
        self.new_expense_name_entry.grid(row=1, column=1, padx=5, pady=(5, 20))
        self.new_expense_amount_entry = ctk.CTkEntry(self.add_expense_frame, placeholder_text="Amount", width=200,
                                                     height=35, corner_radius=50)
        self.new_expense_amount_entry.grid(row=1, column=2, padx=5, pady=(5, 20))
        self.new_expense_period_option = ctk.CTkOptionMenu(self.add_expense_frame,
                                                           values=["Daily", "Weekly", "Bi-weekly", "Monthly",
                                                                   "Bi-monthly", "Quarterly", "Yearly"],
                                                           width=100, height=35, corner_radius=50, anchor="e")
        self.new_expense_period_option.set("Monthly")
        self.new_expense_period_option.grid(row=1, column=3, padx=5, pady=(5, 20))
        self.new_expense_tracked_checkbox = ctk.CTkCheckBox(self.add_expense_frame, text="Track Expense")
        self.new_expense_tracked_checkbox.grid(row=1, column=4, padx=10, pady=(5, 20))
        self.new_expense_tracked_checkbox.select()
        self.separator_label = ctk.CTkLabel(self.add_expense_frame, text="|", font=ctk.CTkFont(size=20, weight="bold"))
        self.separator_label.grid(row=1, column=5, padx=0, pady=(5, 20))
        self.confirm_expense_button = ctk.CTkButton(self.add_expense_frame, text="Confirm", fg_color="Green",
                                                    hover_color="darkgreen", corner_radius=50, width=50, height=35,
                                                    command=self.add_new_expense)
        self.confirm_expense_button.grid(row=1, column=6, padx=0, pady=(5, 20), sticky="w")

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
        self.expense_search_entry.bind("<KeyRelease>", lambda e: self.refresh_expense_list())
        self.expense_search_entry.grid(row=0, column=1, padx=5, sticky="ew")

        self.expense_sort_options = ctk.CTkOptionMenu(self.expenses_toolbar_frame,
                                                      values=["Name", "Cost", "Period", "Tracked"], width=100,
                                                      height=35, corner_radius=50)
        self.expense_sort_options.set("Name")
        self.expense_sort_options.configure(command=lambda choice: self.refresh_expense_list())
        self.expense_sort_options.grid(row=0, column=2, padx=5)

        self.expense_sort_direction_button = ctk.CTkButton(self.expenses_toolbar_frame, text="↑", width=35, height=35,
                                                           corner_radius=50, command=self.toggle_sort_direction)
        self.expense_sort_direction_button.grid(row=0, column=3, padx=5)

        # region List headers
        self.expenses_header_frame = ctk.CTkFrame(self.expenses_list_frame, corner_radius=50, fg_color="transparent")
        self.expenses_header_frame.grid(row=1, column=0, sticky="ew", padx=10)

        columns = {
            0: ("Name", 3),
            1: ("Cost", 2),
            2: ("Period", 2),
            3: ("Tracked", 1),
            4: (" ", 0),
            5: ("Edit", 1),
            6: ("Remove", 1)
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

    # region Add expenses methods
    def load_expenses(self):
        if self.account_id is None:
            self.expenses = {}
        else:
            expenses = get_expenses(self.account_id, db_path=self.db_path)

            self.expenses = {expense["id"]: expense for expense in expenses}

        self.update_summary()
        self.refresh_expense_list()

    def add_new_expense(self):
        if self.account_id is None:
            CTkMessagebox(
                title="Database error",
                message="No account is currently selected",
                icon="error"
            )
            return

        try:
            name = self.new_expense_name_entry.get().strip()
            amount_txt = self.new_expense_amount_entry.get().strip()
            period = self.new_expense_period_option.get()
            is_tracked = bool(self.new_expense_tracked_checkbox.get())

            amount = float(amount_txt)

            if not name or amount <= 0:
                raise ValueError

            add_expense(self.account_id, name, amount, period, is_tracked, db_path=self.db_path)

            self.clear_new_expenses()
            self.load_expenses()

        except ValueError:
            CTkMessagebox(
                title="Invalid Input",
                message="Please enter a valid name and an amount greater than zero.",
                icon="cancel"
            )

    def clear_new_expenses(self):
        self.new_expense_name_entry.delete(0, "end")
        self.new_expense_amount_entry.delete(0, "end")
        self.new_expense_period_option.set("Monthly")
        self.new_expense_tracked_checkbox.select()

        self.focus_set()

    # region Edit expenses methods
    def edit_expense(self, expense_id):
        if self.currently_editing_expense_id is not None:
            CTkMessagebox(title="Invalid action", message="You cannot edit one expense at a time.", icon="cancel")
            return

        self.currently_editing_expense_id = expense_id
        widgets = self.expense_widgets[expense_id]

        widgets["original_name"] = widgets["name"].get()
        widgets["original_amount"] = widgets["amount"].get()
        widgets["original_period"] = widgets["period"].get()
        widgets["original_tracked"] = widgets["tracked"].get()

        widgets["name"].configure(state="normal", border_color="yellow")
        widgets["amount"].configure(state="normal", border_color="yellow")
        widgets["period"].configure(state="normal")
        widgets["tracked"].configure(state="normal")

        widgets["edit_button"].grid_forget()
        widgets["remove_button"].grid_forget()

        widgets["confirm_button"].grid(row=widgets["row"], column=5, padx=5, pady=5)
        widgets["cancel_button"].grid(row=widgets["row"], column=6, padx=5, pady=5)

    def save_modified_expense(self, expense_id):
        widgets = self.expense_widgets[expense_id]

        name = widgets["name"].get().strip()
        amount_txt = widgets["amount"].get().strip()
        period = widgets["period"].get()
        tracked = bool(widgets["tracked"].get())

        try:
            amount = float(amount_txt)

            updated = update_expense(self.account_id, expense_id, name, amount, period, tracked, db_path=self.db_path)

            if not updated:
                CTkMessagebox(
                    title="Update Failed",
                    message="Failed to find or update the expense",
                    icon="error"
                )
                return

            self.currently_editing_expense_id = None
            self.load_expenses()
        except ValueError:
            CTkMessagebox(
                title="Invalid Input",
                message="Please enter a valid name and an amount greater than zero.",
                icon="cancel"
            )

    def cancel_editing(self, expense_id):
        widgets = self.expense_widgets[expense_id]

        theme = ctk.ThemeManager.theme["CTkEntry"]
        if widgets["name"]._get_appearance_mode() == "light":
            default = 0
        else:
            default = 1

        widgets["name"].configure(state="normal")
        widgets["name"].delete(0, "end")
        widgets["name"].insert(0, widgets["original_name"])
        widgets["name"].configure(state="disabled", border_color=theme["border_color"][default])

        widgets["amount"].configure(state="normal")
        widgets["amount"].delete(0, "end")
        widgets["amount"].insert(0, widgets["original_amount"])
        widgets["amount"].configure(state="disabled", border_color=theme["border_color"][default])

        widgets["period"].set(widgets["original_period"])
        widgets["period"].configure(state="disabled")

        if widgets["original_tracked"]:
            widgets["tracked"].select()
        else:
            widgets["tracked"].deselect()

        widgets["tracked"].configure(state="disabled")

        widgets["confirm_button"].grid_forget()
        widgets["cancel_button"].grid_forget()

        widgets["edit_button"].grid(row=widgets["row"], column=5, padx=5, pady=5)
        widgets["remove_button"].grid(row=widgets["row"], column=6, padx=5, pady=5)

        self.currently_editing_expense_id = None

    # region Remove expenses methods
    def remove_expense(self, expense_id):
        if self.currently_editing_expense_id is not None:
            CTkMessagebox(
                title="Invalid Action",
                message="Please finish editing the current expense first.",
                icon="warning"
            )
            return

        response = CTkMessagebox(
            title="Remove expense",
            message=(
                "\nHow would you like to remove the expense?\n\n\n"
                "Deactivate: Delete the expense and preserve its payment history.\n\n"
                "Delete: PERMAMENTLY DELETE THE EXPENSE AND ITS PAYMENT HISTORY\n\n"
                "Cancel: Keep the expense.\n"
            ),
            icon="question",
            option_3="Deactivate",
            option_2="PERMAMENTLY DELETE",
            option_1="Cancel",
            button_color="#E6A0A0",
            button_hover_color="#C62828",
            width=450,
            height=250
        ).get()

        if response == "Deactivate":
            deactivate_expense(self.account_id, expense_id, db_path=self.db_path)

        elif response == "PERMAMENTLY DELETE":
            delete_expense(self.account_id, expense_id, db_path=self.db_path)

        else:
            return

        self.load_expenses()

    # region Filter/sort methods
    def filter_expenses(self):
        search_query = self.expense_search_entry.get().strip().lower()

        return [
            (expense_id, expense)
            for expense_id, expense in self.expenses.items()
            if search_query in expense["name"].lower()
        ]

    def sort_expenses(self, expenses):
        sort_by = self.expense_sort_options.get()

        if sort_by == "Name":
            key = lambda item: item[1]["name"].lower()
        elif sort_by == "Cost":
            key = lambda item: item[1]["amount"]
        elif sort_by == "Period":
            period_order = {
                "Daily": 1,
                "Weekly": 2,
                "Bi-weekly": 3,
                "Monthly": 4,
                "Bi-monthly": 5,
                "Quarterly": 6,
                "Yearly": 7
            }
            key = lambda item: period_order[item[1]["period"]]
        elif sort_by == "Tracked":
            key = lambda item: not item[1]["is_tracked"]
        else:
            return expenses

        return sorted(expenses, key=key, reverse=not self.sort_ascending)

    def toggle_sort_direction(self):
        self.sort_ascending = not self.sort_ascending

        if self.sort_ascending:
            self.expense_sort_direction_button.configure(text="↑")
        else:
            self.expense_sort_direction_button.configure(text="↓")

        self.refresh_expense_list()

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

    # region GUI update methods
    def update_summary(self):
        yearly_total = 0.0

        occurrences_per_year = {
            "Daily": 365,
            "Weekly": 52,
            "Bi-weekly": 26,
            "Monthly": 12,
            "Bi-monthly": 6,
            "Quarterly": 4,
            "Yearly": 1
        }

        for expense in self.expenses.values():
            yearly_total += (expense["amount"] * occurrences_per_year[expense["period"]])

        monthly_total = yearly_total / 12

        self.monthly_expenses_label.configure(text=f"Monthly Expenses: {monthly_total:,.2f}")
        self.yearly_expenses_label.configure(text=f"Yearly Expenses: {yearly_total:,.2f}")

    def refresh_expense_list(self):
        self.clear_expense_list()

        expenses = self.filter_expenses()
        expenses = self.sort_expenses(expenses)

        if not self.expenses:
            empty_label = ctk.CTkLabel(self.expenses_scrollable_frame, text="No expenses has been added yet",
                                       font=ctk.CTkFont(size=16))
            empty_label.grid(row=0, column=0, columnspan=7, pady=20)
            return

        for counter, (expense_id, expense) in enumerate(expenses):
            row = counter

            name_entry = ctk.CTkEntry(self.expenses_scrollable_frame, height=35, corner_radius=50)
            name_entry.insert(0, expense["name"])
            name_entry.configure(state="disabled")
            name_entry.grid(row=row, column=0, padx=5, pady=5, sticky="ew")

            amount_entry = ctk.CTkEntry(self.expenses_scrollable_frame, height=35, corner_radius=50)
            amount_entry.insert(0, expense["amount"])
            amount_entry.configure(state="disabled")
            amount_entry.grid(row=row, column=1, padx=5, pady=5, sticky="ew")

            period_option = ctk.CTkOptionMenu(self.expenses_scrollable_frame,
                                              values=["Daily", "Weekly", "Bi-weekly", "Monthly", "Bi-monthly",
                                                      "Quarterly", "Yearly"], height=35, corner_radius=50)
            period_option.set(expense["period"])
            period_option.configure(state="disabled")
            period_option.grid(row=row, column=2, padx=5, pady=5, sticky="ew")

            tracked_checkbox = ctk.CTkCheckBox(self.expenses_scrollable_frame, text="")
            tracked_checkbox.select() if expense["is_tracked"] else tracked_checkbox.deselect()
            tracked_checkbox.configure(state="disabled")
            tracked_checkbox.grid(row=row, column=3, padx=5, pady=5, sticky="e")

            expense_buttons_separator = ctk.CTkLabel(self.expenses_scrollable_frame, text="|",
                                                     font=ctk.CTkFont(size=20, weight="bold"))
            expense_buttons_separator.grid(row=row, column=4, padx=5, pady=5)

            edit_button = ctk.CTkButton(self.expenses_scrollable_frame, text="Edit", fg_color="blue",
                                        hover_color="darkblue", corner_radius=50, height=35, width=70,
                                        command=lambda eid=expense_id: self.edit_expense(eid))
            edit_button.grid(row=row, column=5, padx=5, pady=5)

            remove_button = ctk.CTkButton(self.expenses_scrollable_frame, text="Remove", fg_color="red",
                                          hover_color="darkred", corner_radius=50, height=35, width=70,
                                          command=lambda eid=expense_id: self.remove_expense(eid))
            remove_button.grid(row=row, column=6, padx=5, pady=5)

            confirm_button = ctk.CTkButton(self.expenses_scrollable_frame, text="Confirm", fg_color="green",
                                           hover_color="darkgreen", corner_radius=50, height=35, width=70,
                                           command=lambda eid=expense_id: self.save_modified_expense(eid))

            cancel_button = ctk.CTkButton(self.expenses_scrollable_frame, text="Cancel", fg_color="red",
                                          hover_color="darkred", corner_radius=50, height=35, width=70,
                                          command=lambda eid=expense_id: self.cancel_editing(eid))

            self.expense_widgets[expense_id] = {
                "name": name_entry,
                "amount": amount_entry,
                "period": period_option,
                "tracked": tracked_checkbox,
                "edit_button": edit_button,
                "remove_button": remove_button,
                "confirm_button": confirm_button,
                "cancel_button": cancel_button,
                "row": row
            }

    def clear_expense_list(self):
        for widget in self.expenses_scrollable_frame.winfo_children():
            widget.grid_remove()

        self.expense_widgets = {}
