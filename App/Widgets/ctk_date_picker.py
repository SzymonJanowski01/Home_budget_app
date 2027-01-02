import tkinter as tk
import customtkinter as ctk
from datetime import datetime
import calendar


class CTkDatePicker(ctk.CTkFrame):
    def __init__(self, master=None, **kwargs):

        super().__init__(master, **kwargs)

        self.date_entry = ctk.CTkEntry(self)
        self.date_entry.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        self.calendar_button = ctk.CTkButton(self, text="▼", width=20, command=self.open_calendar)
        self.calendar_button.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        self.popup = None
        self.selected_date = None
        self.date_format = "%d/%m/%Y"
        self.allow_manual_input = True
        self.allow_change_month = True
        self.add_months = 0
        self.subtract_months = 0
        self.on_date_selected = None

        self.view_mode = "day"

        self.year_range_start = None
        self.year_range_size = 12

        self.month_names = [calendar.month_name[i] for i in range(1, 13)]

    def set_date_format(self, date_format):

        self.date_format = date_format

    def set_localization(self, localization):

        import locale
        locale.setlocale(locale.LC_ALL, localization)
        locale.setlocale(locale.LC_NUMERIC, "C")

    def open_calendar(self):

        if self.popup is not None:
            try:
                if self.popup.winfo_exists():
                    self.popup.destroy()
                    return
            except tk.TclError:
                pass

        self.popup = ctk.CTkToplevel(self)

        self.popup.title("Select Date")
        self.popup.resizable(False, False)

        self.popup.transient(self.winfo_toplevel())

        # Calculate popup position
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()

        self.popup.geometry(f"+{x}+{y}")

        # Calculate initial month
        now = datetime.now()

        if self.add_months < 0 or self.subtract_months < 0:
            raise ValueError("Month offsets cannot be negative")

        total_months = self.add_months - self.subtract_months

        month_index = (now.year * 12 + now.month - 1) + total_months

        self.current_year = month_index // 12
        self.current_month = month_index % 12 + 1

        self.view_mode = "day"
        self.year_range_start = self.current_year - 5
        self.build_calendar()

        # Calculate the final size ONCE
        self.popup.update_idletasks()

        width = self.calendar_frame.winfo_reqwidth()
        height = self.calendar_frame.winfo_reqheight()

        # Include the outer frame padding
        padding_x = 16
        padding_y = 16

        self.calendar_frame.configure(width=width, height=height)
        self.calendar_frame.grid_propagate(False)

        self.picker_frame.configure(width=self.picker_frame.winfo_width(),
                                    height=self.picker_frame.winfo_height())
        self.picker_frame.grid_propagate(False)

        self.popup.geometry(f"{width + padding_x}x{height + padding_y}+{x}+{y}")

        self.popup.after(100, self.popup.focus)

    def build_calendar(self):

        self.calendar_frame = ctk.CTkFrame(self.popup)
        self.calendar_frame.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        self.calendar_frame.grid_columnconfigure(0, weight=1)
        self.calendar_frame.grid_rowconfigure(1, weight=1)

        # HEADER FRAME
        self.header_frame = ctk.CTkFrame(self.calendar_frame, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=4, pady=(4, 8))

        self.header_frame.grid_columnconfigure(1, weight=1)

        if self.allow_change_month:
            self.prev_month_button = ctk.CTkButton(self.header_frame, text="<", width=35,
                                                   command=self.prev_month)
            self.prev_month_button.grid(row=0, column=0)

        self.month_label = ctk.CTkButton(self.header_frame, text="", fg_color="transparent",
                                         hover_color=("gray80", "gray20"), text_color=("black", "white"),
                                         border_width=1, border_color=("gray60", "gray40"),
                                         command=self.show_month_picker)
        self.month_label.grid(row=0, column=1, sticky="ew")

        if self.allow_change_month:
            self.next_month_button = ctk.CTkButton(self.header_frame, text=">", width=35,
                                                   command=self.next_month)
            self.next_month_button.grid(row=0, column=2)

        # PICKER FRAME
        self.picker_frame = ctk.CTkFrame(self.calendar_frame, fg_color="transparent")
        self.picker_frame.grid(row=1, column=0, sticky="nsew", padx=4, pady=(2, 8))

        self.weekday_labels = []

        days = [calendar.day_name[i][:3].capitalize() for i in range(7)]

        for col, day in enumerate(days):
            lbl = ctk.CTkLabel(self.picker_frame, text=day)
            lbl.grid(row=0, column=col, sticky="nsew")
            self.weekday_labels.append(lbl)

        self.day_buttons = []

        for row in range(6):
            for col in range(7):
                btn = ctk.CTkButton(self.picker_frame, text="", width=3, fg_color="transparent",
                                    command=lambda: None)
                btn.grid(row=row + 1, column=col, sticky="nsew")
                self.day_buttons.append(btn)

        self.refresh_calendar()

    def refresh_calendar(self):

        # DAY PICKER
        if self.view_mode == "day":

            self.month_label.configure(
                text=f"{calendar.month_name[self.current_month].capitalize()}, {self.current_year}",
                command=self.show_month_picker
            )

            for col in range(7):
                self.picker_frame.grid_columnconfigure(col, weight=1, uniform="picker_columns")

            for row in range(7):
                self.picker_frame.grid_rowconfigure(row, weight=1, uniform="picker_rows")

            for lbl in self.weekday_labels:
                lbl.grid()

            month_days = calendar.monthcalendar(self.current_year, self.current_month)
            flat_days = [day for week in month_days for day in week]
            flat_days += [0] * (42 - len(flat_days))

            for i, (btn, day) in enumerate(zip(self.day_buttons, flat_days)):
                row = i // 7 + 1
                col = i % 7

                btn.grid(row=row, column=col, sticky="nsew", padx=3, pady=3)

                if day == 0:
                    btn.configure(text="", state="disabled", command=lambda: None)
                else:
                    btn.configure(text=str(day), state="normal",
                                  command=lambda d=day: self.select_date(d))

        # MONTH PICKER
        elif self.view_mode == "month":

            self.month_label.configure(text=str(self.current_year), command=self.show_year_picker)

            for lbl in self.weekday_labels:
                lbl.grid_remove()

            for col in range(7):
                self.picker_frame.grid_columnconfigure(col, weight=0, uniform="")

            for row in range(7):
                self.picker_frame.grid_rowconfigure(row, weight=0, uniform="")

            for col in range(4):
                self.picker_frame.grid_columnconfigure(col, weight=1, uniform="picker_columns")

            for col in range(4, 7):
                self.picker_frame.grid_columnconfigure(col, weight=0, uniform="")

            for row in range(3):
                self.picker_frame.grid_rowconfigure(row, weight=1, uniform="picker_rows")

            for i, btn in enumerate(self.day_buttons):
                if i < 12:
                    row = i // 4
                    col = i % 4

                    btn.grid(row=row, column=col, sticky="nsew")
                    btn.configure(text=self.month_names[i][:3], state="normal",
                                  command=lambda m=i + 1: self.select_month(m))
                else:
                    btn.grid_remove()

        # YEAR PICKER
        elif self.view_mode == "year":

            start = self.year_range_start
            end = start + self.year_range_size - 1

            self.month_label.configure(text=f"{start} - {end}", command=lambda: None)

            for lbl in self.weekday_labels:
                lbl.grid_remove()

            for col in range(7):
                self.picker_frame.grid_columnconfigure(col, weight=0, uniform="")

            for row in range(7):
                self.picker_frame.grid_rowconfigure(row, weight=0, uniform="")

            for col in range(4):
                self.picker_frame.grid_columnconfigure(col, weight=1, uniform="picker_columns")

            for col in range(4, 7):
                self.picker_frame.grid_columnconfigure(col, weight=0, uniform="")

            for row in range(3):
                self.picker_frame.grid_rowconfigure(row, weight=1, uniform="picker_rows")

            for i, btn in enumerate(self.day_buttons):
                if i < self.year_range_size:
                    year = start + i
                    row = i // 4
                    col = i % 4

                    btn.grid(row=row, column=col, sticky="nsew")
                    btn.configure(text=str(year), state="normal",
                                  command=lambda y=year: self.select_year(y))
                else:
                    btn.grid_remove()

    def prev_month(self):

        if self.view_mode == "day":
            if self.current_month == 1:
                self.current_month = 12
                self.current_year -= 1
            else:
                self.current_month -= 1

        elif self.view_mode == "month":
            self.current_year -= 1

        elif self.view_mode == "year":
            self.year_range_start -= self.year_range_size

        self.refresh_calendar()

    def next_month(self):

        if self.view_mode == "day":
            if self.current_month == 12:
                self.current_month = 1
                self.current_year += 1
            else:
                self.current_month += 1

        elif self.view_mode == "month":
            self.current_year += 1

        elif self.view_mode == "year":
            self.year_range_start += self.year_range_size

        self.refresh_calendar()

    def show_month_picker(self):
        self.view_mode = "month"
        self.refresh_calendar()

    def show_year_picker(self):
        self.view_mode = "year"

        self.year_range_start = self.current_year - 5

        self.refresh_calendar()

    def select_year(self, year):
        self.current_year = year
        self.view_mode = "month"
        self.refresh_calendar()

    def select_month(self, month):
        self.current_month = month
        self.view_mode = "day"
        self.refresh_calendar()


    def select_date(self, day):

        self.selected_date = datetime(self.current_year, self.current_month, day)
        # Temporarily enable the entry to set the date
        self.date_entry.configure(state='normal')
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, self.selected_date.strftime(self.date_format))
        # Restore the disabled state if necessary
        if not self.allow_manual_input:
            self.date_entry.configure(state='disabled')
        self.popup.destroy()
        self.popup = None

        if self.on_date_selected is not None:
            self.on_date_selected()

    def get_date(self):

        return self.date_entry.get()

    def set_allow_manual_input(self, value):

        self.allow_manual_input = value
        if not value:
            self.date_entry.configure(state='disabled')
        else:
            self.date_entry.configure(state='normal')

    def set_allow_change_month(self, value):

        self.allow_change_month = value

    def set_change_months(self, add_or_sub, value):

        if add_or_sub == "add":
            self.add_months = value
        elif add_or_sub == "sub":
            self.subtract_months = value
        else:
            raise ValueError("Invalid value for add_or_sub. Must be 'add' or 'sub'")
