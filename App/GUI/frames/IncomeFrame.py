import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from Database.database import (get_members, add_member, update_member, delete_member, get_monthly_expenses_total,
                               DATABASE_PATH)


class IncomeFrame(ctk.CTkFrame):
    def __init__(self, parent, account_id=None, db_path=DATABASE_PATH, **kwargs):
        super().__init__(parent, **kwargs)

        self.account_id = account_id
        self.db_path = db_path

        # Master frame geometry
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Sub frames initialization
        self.income_split_frame = ctk.CTkFrame(self, corner_radius=20)
        self.income_split_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.user_management_frame = ctk.CTkFrame(self, corner_radius=20)
        self.user_management_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.user_list_frame = ctk.CTkFrame(self, corner_radius=20)
        self.user_list_frame.grid(row=2, column=0, sticky="nsew", padx=5, pady=5)

        # Sub frames geometry
        self.income_split_frame.columnconfigure(0, weight=1)

        self.user_management_frame.columnconfigure((1, 2, 3), weight=0)
        self.user_management_frame.columnconfigure((0, 4), weight=1)

        self.user_list_frame.columnconfigure((1, 2, 3, 4, 5, 6, 7, 8), weight=0)
        self.user_list_frame.columnconfigure((0, 9), weight=1)

        # Window flags
        self.currently_editing_user_id = None

        # User_management_frame widgets
        self.label = ctk.CTkLabel(self.income_split_frame, text="Chose income split:",
                                  font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, columnspan=100, pady=(20, 10), padx=20)

        self.budget_split_button = ctk.CTkSegmentedButton(self.income_split_frame, corner_radius=50, height=35,
                                                          border_width=5, selected_color=("gray75", "gray25"),
                                                          selected_hover_color=("gray70", "gray30"),
                                                          values=["Equal", "Proportionate"],
                                                          command=self.on_segmented_button_click)
        self.budget_split_button.grid(row=1, column=0, columnspan=100, pady=(0, 15), padx=10)
        # TODO: get split button selection from db
        self.budget_split_button.set("Equal")

        self.new_user_name_entry = ctk.CTkEntry(self.user_management_frame, placeholder_text="Enter user name",
                                                width=200, height=35, corner_radius=50)
        self.new_user_name_entry.bind("<Return>", lambda e: self.confirm_user_button_event())
        self.new_user_name_entry.grid(row=3, column=1, padx=5, pady=(15, 15))
        self.new_user_income_entry = ctk.CTkEntry(self.user_management_frame, placeholder_text="Enter user income",
                                                  width=200, height=35, corner_radius=50)
        self.new_user_income_entry.bind("<Return>", lambda e: self.confirm_user_button_event())
        self.new_user_income_entry.grid(row=3, column=2, padx=5, pady=(15, 15))
        self.confirm_user_button = ctk.CTkButton(self.user_management_frame, text="Confirm", fg_color="blue",
                                                 hover_color="darkblue", corner_radius=50, height=35, width=20,
                                                 command=self.confirm_user_button_event)
        self.confirm_user_button.grid(row=3, column=3, padx=5, pady=(15, 15))

        self.add_users_label = ctk.CTkLabel(self.user_management_frame, text="Let's add some users to get started!",
                                            font=ctk.CTkFont(size=16))

        self.users = {}

        if self.account_id is None:
            self.cumulative_monthly_expenses = 0.0
        else:
            self.cumulative_monthly_expenses = get_monthly_expenses_total(self.account_id, db_path=self.db_path)

        self.load_users()

    def on_segmented_button_click(self, value) -> None:
        self.budget_split_button.set(value)
        self.load_users()

    def confirm_user_button_event(self) -> None:
        if len(self.users) >= 5:
            CTkMessagebox(
                title="User Limit Reached",
                message="You have reached the maximum number of users (5).",
                icon="warning"
            )
            return

        if self.account_id is None:
            CTkMessagebox(
                title="Database Error",
                message="No account is currently selected.",
                icon="warning"
            )
            return

        try:
            name = self.new_user_name_entry.get().strip()
            income_text = self.new_user_income_entry.get().strip()
            income = float(income_text) if income_text else 0.0

            if not name or income < 0:
                raise ValueError

            add_member(self.account_id, name, income, db_path=self.db_path)

            self.new_user_name_entry.delete(0, "end")
            self.new_user_income_entry.delete(0, "end")
            self.focus_set()

            self.load_users()

        except ValueError:
            CTkMessagebox(
                title="Invalid Input",
                message="Please enter a valid name and a non-negative income.",
                icon="cancel"
            )

    def load_users(self) -> None:
        self.clear_user_list()
        self.user_widgets = {}

        if self.account_id is None:
            self.users = {}
        else:
            members = get_members(self.account_id, db_path=self.db_path)
            self.users = {
                member["id"]: {
                    "name": member["name"],
                    "income": member["monthly_income"]
                }
                for member in members
            }

        if len(self.users) == 0:
            self.add_users_label.grid(row=6, column=0, columnspan=100, pady=(0, 15), padx=20)
            return

        self.add_users_label.grid_forget()
        users_total_income = sum(user["income"] for user in self.users.values())

        name_label = ctk.CTkLabel(self.user_list_frame, text="Name:", font=ctk.CTkFont(size=20, weight="bold"))
        name_label.grid(row=0, column=1, padx=5, pady=10)
        earnings_label = ctk.CTkLabel(self.user_list_frame, text="Earnings:",
                                      font=ctk.CTkFont(size=20, weight="bold"))
        earnings_label.grid(row=0, column=2, padx=5, pady=10)
        contribution_label = ctk.CTkLabel(self.user_list_frame, text="Contribution:",
                                          font=ctk.CTkFont(size=20, weight="bold"))
        contribution_label.grid(row=0, column=4, padx=5, pady=10)
        for counter, (user_id, user_items) in enumerate(self.users.items()):
            name_entry = ctk.CTkEntry(self.user_list_frame, width=200, height=35, corner_radius=50)
            name_entry.insert(0, user_items["name"])
            name_entry.grid(row=1 + counter, column=1, padx=5, pady=10)
            name_entry.bind("<Return>", lambda e, uid=user_id: self.save_modified_user(uid))
            name_entry.configure(state="disabled")
            income_entry = ctk.CTkEntry(self.user_list_frame, width=200, height=35, corner_radius=50)
            income_entry.insert(0, str(user_items["income"]))
            income_entry.grid(row=1 + counter, column=2, padx=5, pady=10)
            income_entry.bind("<Return>", lambda e, uid=user_id: self.save_modified_user(uid))
            income_entry.configure(state="disabled")
            grid_splitter = ctk.CTkLabel(self.user_list_frame, text="|", font=ctk.CTkFont(size=20, weight="bold"))
            grid_splitter.grid(row=1 + counter, column=3, padx=5, pady=10)
            contribution = ctk.CTkEntry(self.user_list_frame, width=200, height=35, corner_radius=50)
            contribution.grid(row=1 + counter, column=4, padx=5, pady=10)
            if not self.cumulative_monthly_expenses:
                contribution.insert(0, "No montly expenses.")
                contribution.configure(border_color="yellow")
            elif self.cumulative_monthly_expenses > users_total_income:
                contribution.insert(0, "Not enough funds")
                contribution.configure(border_color="darkred")
            else:
                if self.budget_split_button._current_value == "Equal":
                    if any(user["income"] < (self.cumulative_monthly_expenses / len(self.users)) for user in
                           self.users.values()):
                        contribution.insert(0, "Equal split not attainable")
                        contribution.configure(border_color="darkred")
                    else:
                        contribution.insert(0, round((self.cumulative_monthly_expenses / len(self.users)), 1))
                elif self.budget_split_button._current_value == "Proportionate":
                    contribution.insert(0, round(
                        float((user_items["income"] / users_total_income) * self.cumulative_monthly_expenses), 1))
            contribution.configure(state="disabled")
            grid_splitter_2 = ctk.CTkLabel(self.user_list_frame, text="|", font=ctk.CTkFont(size=20, weight="bold"))
            grid_splitter_2.grid(row=1 + counter, column=5, padx=5, pady=10)
            edit_button = ctk.CTkButton(self.user_list_frame, text="Edit", fg_color="blue", hover_color="darkblue",
                                        corner_radius=50, height=35, width=20,
                                        command=lambda uid=user_id: self.edit_user(uid))
            edit_button.grid(row=1 + counter, column=6, padx=5, pady=10)
            remove_button = ctk.CTkButton(self.user_list_frame, text="Remove", fg_color="red",
                                          hover_color="darkred", corner_radius=50, height=35, width=20,
                                          command=lambda uid=user_id: self.remove_user(uid))
            remove_button.grid(row=1 + counter, column=7, padx=5, pady=10)

            # Hidden buttons
            confirm_button = ctk.CTkButton(self.user_list_frame, text="Confirm", fg_color="green",
                                           hover_color="darkgreen", corner_radius=50, height=35, width=20,
                                           command=lambda uid=user_id: self.save_modified_user(uid))
            cancel_button = ctk.CTkButton(self.user_list_frame, text="Cancel", fg_color="red",
                                          hover_color="darkred", corner_radius=50, height=35, width=20,
                                          command=lambda uid=user_id: self.cancel_editing(uid))

            self.user_widgets[user_id] = {
                "name": name_entry,
                "income": income_entry,
                "edit_button": edit_button,
                "remove_button": remove_button,
                "confirm_button": confirm_button,
                "cancel_button": cancel_button,
                "row": 1 + counter
            }

    def edit_user(self, user_id: int) -> None:
        if self.currently_editing_user_id:
            CTkMessagebox(title="Invalid action",
                          message="You can only edit one user at a time.",
                          icon="cancel")
            return

        self.currently_editing_user_id = user_id
        widgets = self.user_widgets[user_id]

        # Capture original values for restoring if no values has changed
        widgets["original_name"] = widgets["name"].get()
        widgets["original_income"] = widgets["income"].get()

        widgets["name"].configure(state="normal", border_color="Yellow")
        widgets["income"].configure(state="normal", border_color="Yellow")

        widgets["edit_button"].grid_forget()
        widgets["remove_button"].grid_forget()
        widgets["confirm_button"].grid(row=widgets["row"], column=6, padx=5, pady=10)
        widgets["cancel_button"].grid(row=widgets["row"], column=7, padx=5, pady=10)

    def save_modified_user(self, user_id: int) -> None:
        widgets = self.user_widgets[user_id]

        name = widgets["name"].get().strip()
        income_text = widgets["income"].get().strip()

        try:
            income = float(income_text) if income_text else 0.0

            if not name or income < 0:
                raise ValueError

            updated = update_member(self.account_id,
                                    user_id,
                                    widgets["name"].get(),
                                    float(widgets["income"].get()),
                                    db_path=self.db_path
                                    )

            if not updated:
                CTkMessagebox(
                    title="Error",
                    message="Could not update the selected member.",
                    icon="warning"
                )
                return

        except ValueError:
            CTkMessagebox(
                title="Invalid Input",
                message="Please enter a valid name and a non-negative income.",
                icon="cancel"
            )
            return

        self.currently_editing_user_id = None
        self.load_users()

    def cancel_editing(self, user_id: int) -> None:
        widgets = self.user_widgets[user_id]

        # Get window theme to ensure proper default border color
        theme = ctk.ThemeManager.theme["CTkEntry"]
        if widgets["name"]._get_appearance_mode() == "light":
            default = 0
        else:
            default = 1

        # Restore entries to their original state
        widgets["name"].delete(0, "end")
        widgets["name"].insert(0, widgets["original_name"])
        widgets["name"].configure(state="disabled", border_color=theme["border_color"][default])
        widgets["income"].delete(0, "end")
        widgets["income"].insert(0, widgets["original_income"])
        widgets["income"].configure(state="disabled", border_color=theme["border_color"][default])

        # Bring back original buttons
        widgets["confirm_button"].grid_forget()
        widgets["cancel_button"].grid_forget()
        widgets["edit_button"].grid(row=widgets["row"], column=6, padx=5, pady=10)
        widgets["remove_button"].grid(row=widgets["row"], column=7, padx=5, pady=10)

        self.currently_editing_user_id = None

    def remove_user(self, user_id: int) -> None:
        deleted = delete_member(self.account_id, user_id, db_path=self.db_path)

        if not deleted:
            CTkMessagebox(
                title="Error",
                message="Could not remove the selected member.",
                icon="warning"
            )
            return

        self.load_users()

    def refresh(self):
        if self.account_id is None:
            self.cumulative_monthly_expenses = 0.0
        else:
            self.cumulative_monthly_expenses = get_monthly_expenses_total(self.account_id, db_path=self.db_path)

        self.load_users()

    def clear_user_list(self) -> None:
        for w in self.user_list_frame.winfo_children():
            w.destroy()
