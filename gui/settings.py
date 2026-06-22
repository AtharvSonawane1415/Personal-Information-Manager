import customtkinter as ctk
from database import get_fuel_prices, update_fuel_price

class SettingsView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.label = ctk.CTkLabel(self, text="Fuel Price Management", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, padx=20, pady=20)

        self.prices_frame = ctk.CTkFrame(self)
        self.prices_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")

        self.load_prices()

    def load_prices(self):
        for widget in self.prices_frame.winfo_children():
            widget.destroy()

        prices = get_fuel_prices()

        row = 0
        self.entries = {}
        for fuel_type, price in prices.items():
            lbl = ctk.CTkLabel(self.prices_frame, text=f"{fuel_type}:")
            lbl.grid(row=row, column=0, padx=10, pady=10, sticky="e")

            entry = ctk.CTkEntry(self.prices_frame)
            entry.insert(0, str(price))
            entry.grid(row=row, column=1, padx=10, pady=10, sticky="w")
            self.entries[fuel_type] = entry

            row += 1

        self.save_button = ctk.CTkButton(self.prices_frame, text="Update Prices", command=self.save_prices)
        self.save_button.grid(row=row, column=0, columnspan=2, padx=10, pady=20)

    def save_prices(self):
        try:
            for fuel_type, entry in self.entries.items():
                new_price = float(entry.get())
                update_fuel_price(fuel_type, new_price)
            ctk.CTkLabel(self, text="Prices updated successfully!", text_color="green").grid(row=2, column=0)
        except ValueError:
            ctk.CTkLabel(self, text="Invalid input. Please enter numbers.", text_color="red").grid(row=2, column=0)
