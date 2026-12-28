import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from PIL import Image

from GUI.frames.HomeFrame import HomeFrame
from GUI.frames.IncomeFrame import IncomeFrame
from GUI.frames.ExpensesFrame import ExpensesFrame
from GUI.frames.PaymentTrackerFrame import PaymentTrackerFrame
from GUI.frames.AnalyticsFrame import AnalyticsFrame
from GUI.frames.HistoryFrame import HistoryFrame
from Database.database import DATABASE_PATH


class MainWindow(ctk.CTkFrame):
    def __init__(self, master, account_id=None, db_path=DATABASE_PATH, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.account_id = account_id
        self.db_path = db_path

        self.account_id = account_id

        self.pack(fill="both", expand=True)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self._current_frame = "Home"

        # Navigation frame
        self.nav_frame = ctk.CTkFrame(self, corner_radius=0)
        self.nav_frame.grid(row=0, column=0, sticky="nsew")
        self.nav_frame.grid_rowconfigure(6, weight=1)

        # Other frames navigation buttons
        self.nav_buttons = {}
        self.nav_buttons["HomeFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40, border_spacing=10,
                                                      text="Home",
                                                      fg_color="transparent", text_color=("gray10", "gray90"),
                                                      hover_color=("gray70", "gray30"), anchor="w",
                                                      font=ctk.CTkFont(size=15),
                                                      command=lambda: self.show_frame("HomeFrame"))
        self.nav_buttons["HomeFrame"].grid(row=0, column=0, sticky="ew")

        self.nav_buttons["IncomeFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40, border_spacing=10,
                                                        text="Income",
                                                        fg_color="transparent", text_color=("gray10", "gray90"),
                                                        hover_color=("gray70", "gray30"), anchor="w",
                                                        font=ctk.CTkFont(size=15),
                                                        command=lambda: self.show_frame("IncomeFrame"))
        self.nav_buttons["IncomeFrame"].grid(row=1, column=0, sticky="ew")

        self.nav_buttons["ExpensesFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40, border_spacing=10,
                                                          text="Expenses", fg_color="transparent",
                                                          text_color=("gray10", "gray90"),
                                                          hover_color=("gray70", "gray30"),
                                                          anchor="w", font=ctk.CTkFont(size=15),
                                                          command=lambda: self.show_frame("ExpensesFrame"))
        self.nav_buttons["ExpensesFrame"].grid(row=2, column=0, sticky="ew")

        self.nav_buttons["PaymentTrackerFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40, border_spacing=10,
                                                          text="Payment Tracker", fg_color="transparent",
                                                          text_color=("gray10", "gray90"),
                                                          hover_color=("gray70", "gray30"),
                                                          anchor="w", font=ctk.CTkFont(size=15),
                                                          command=lambda: self.show_frame("PaymentTrackerFrame"))
        self.nav_buttons["PaymentTrackerFrame"].grid(row=3, column=0, sticky="ew")

        self.nav_buttons["AnalyticsFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40,
                                                           border_spacing=10,
                                                           text="Analytics", fg_color="transparent",
                                                           text_color=("gray10", "gray90"),
                                                           hover_color=("gray70", "gray30"),
                                                           anchor="w", font=ctk.CTkFont(size=15),
                                                           command=lambda: self.show_frame("AnalyticsFrame"))
        self.nav_buttons["AnalyticsFrame"].grid(row=4, column=0, sticky="ew")
        self.nav_buttons["HistoryFrame"] = ctk.CTkButton(self.nav_frame, corner_radius=0, height=40, border_spacing=10,
                                                         text="History", fg_color="transparent",
                                                         text_color=("gray10", "gray90"),
                                                         hover_color=("gray70", "gray30"),
                                                         anchor="w", font=ctk.CTkFont(size=15),
                                                         command=lambda: self.show_frame("HistoryFrame"))
        self.nav_buttons["HistoryFrame"].grid(row=5, column=0, sticky="ew")

        self.appearance_mode_menu = ctk.CTkOptionMenu(self.nav_frame, values=["System", "Light", "Dark"],
                                                      command=self.change_appearance_mode_event)
        self.appearance_mode_menu.grid(row=7, column=0, padx=20, pady=20, sticky="s")

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (HomeFrame, IncomeFrame, ExpensesFrame, AnalyticsFrame, HistoryFrame, PaymentTrackerFrame):
            frame = F(self.container, account_id=self.account_id, db_path=self.db_path, corner_radius=20)
            self.frames[F.__name__] = frame

        self.show_frame("HomeFrame")

    def show_frame(self, frame_name: str) -> None:
        frame = self.frames[frame_name]

        frame.grid(row=0, column=0, sticky="nsew")
        frame.tkraise()

        if frame_name in ("IncomeFrame", "PaymentTrackerFrame"):
            frame.refresh()

        for name, btn in self.nav_buttons.items():
            if name == frame_name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")

    @staticmethod
    def change_appearance_mode_event(new_appearance_mode: str) -> None:
        """
        Changes the appearance mode of the app, from the list of "light", "dark" and "system"

        :param new_appearance_mode: String with the name of new appearance mode
        :return: None
        """
        ctk.set_appearance_mode(new_appearance_mode)
