import customtkinter as ctk
from database import init_db
from gui.settings import SettingsView
from gui.refill import RefillView
from gui.readings import ReadingsView
from gui.dip import DipEntryView
from gui.dashboard import DashboardView
from gui.reports import ReportsView

# Set appearance mode and color theme
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Petrol Pump Tank Management System (Demo)")
        self.geometry("1200x800")

        # Database initialization
        init_db()

        # Configure grid layout (1x2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create sidebar frame with widgets
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Petrol Pump", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.sidebar_button_dashboard = ctk.CTkButton(self.sidebar_frame, text="Dashboard", command=self.sidebar_button_dashboard_event)
        self.sidebar_button_dashboard.grid(row=1, column=0, padx=20, pady=10)

        self.sidebar_button_readings = ctk.CTkButton(self.sidebar_frame, text="Daily Readings", command=self.sidebar_button_readings_event)
        self.sidebar_button_readings.grid(row=2, column=0, padx=20, pady=10)

        self.sidebar_button_dip = ctk.CTkButton(self.sidebar_frame, text="Dip Entry", command=self.sidebar_button_dip_event)
        self.sidebar_button_dip.grid(row=3, column=0, padx=20, pady=10)

        self.sidebar_button_refill = ctk.CTkButton(self.sidebar_frame, text="Fuel Refill", command=self.sidebar_button_refill_event)
        self.sidebar_button_refill.grid(row=4, column=0, padx=20, pady=10)

        self.sidebar_button_reports = ctk.CTkButton(self.sidebar_frame, text="Reports", command=self.sidebar_button_reports_event)
        self.sidebar_button_reports.grid(row=5, column=0, padx=20, pady=10)

        self.sidebar_button_settings = ctk.CTkButton(self.sidebar_frame, text="Settings", command=self.sidebar_button_settings_event)
        self.sidebar_button_settings.grid(row=6, column=0, padx=20, pady=10)

        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode:", anchor="w")
        self.appearance_mode_label.grid(row=8, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Light", "Dark", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=9, column=0, padx=20, pady=(10, 20))

        # Create main content area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.show_dashboard()

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_main_frame()
        self.dashboard_view = DashboardView(self.main_frame)
        self.dashboard_view.pack(fill="both", expand=True)

    def show_readings(self):
        self.clear_main_frame()
        self.readings_view = ReadingsView(self.main_frame)
        self.readings_view.pack(fill="both", expand=True)

    def show_dip(self):
        self.clear_main_frame()
        self.dip_view = DipEntryView(self.main_frame)
        self.dip_view.pack(fill="both", expand=True)

    def show_refill(self):
        self.clear_main_frame()
        self.refill_view = RefillView(self.main_frame)
        self.refill_view.pack(fill="both", expand=True)

    def show_reports(self):
        self.clear_main_frame()
        self.reports_view = ReportsView(self.main_frame)
        self.reports_view.pack(fill="both", expand=True)

    def show_settings(self):
        self.clear_main_frame()
        self.settings_view = SettingsView(self.main_frame)
        self.settings_view.pack(fill="both", expand=True)

    def sidebar_button_dashboard_event(self):
        self.show_dashboard()

    def sidebar_button_readings_event(self):
        self.show_readings()

    def sidebar_button_dip_event(self):
        self.show_dip()

    def sidebar_button_refill_event(self):
        self.show_refill()

    def sidebar_button_reports_event(self):
        self.show_reports()

    def sidebar_button_settings_event(self):
        self.show_settings()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

if __name__ == "__main__":
    app = App()
    app.mainloop()
