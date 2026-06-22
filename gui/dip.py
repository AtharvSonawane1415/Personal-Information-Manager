import customtkinter as ctk
from database import get_tanks, save_dip, get_tank_levels
from datetime import date

class DipEntryView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.label = ctk.CTkLabel(self, text="Actual Dip Entry", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, padx=20, pady=20)

        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")

        # Date
        ctk.CTkLabel(self.form_frame, text="Date:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.date_entry = ctk.CTkEntry(self.form_frame)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # Tank Name
        ctk.CTkLabel(self.form_frame, text="Tank Name:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        tanks = get_tanks()
        tank_names = [t[1] for t in tanks]
        self.tank_var = ctk.StringVar(value=tank_names[0] if tank_names else "")
        self.tank_menu = ctk.CTkOptionMenu(self.form_frame, values=tank_names, variable=self.tank_var)
        self.tank_menu.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        # Actual Dip Level
        ctk.CTkLabel(self.form_frame, text="Actual Dip Level (L):").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.dip_entry = ctk.CTkEntry(self.form_frame)
        self.dip_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        self.save_button = ctk.CTkButton(self.form_frame, text="Save Dip Entry", command=self.save_dip)
        self.save_button.grid(row=3, column=0, columnspan=2, padx=10, pady=20)

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=2, column=0, padx=20, pady=10)

    def save_dip(self):
        try:
            d = self.date_entry.get()
            t = self.tank_var.get()
            actual = float(self.dip_entry.get())

            success, message = save_dip(d, t, actual)
            self.status_label.configure(text=message, text_color="green" if success else "red")
        except ValueError:
            self.status_label.configure(text="Invalid input. Please enter a number.", text_color="red")
