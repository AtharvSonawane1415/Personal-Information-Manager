import customtkinter as ctk
from database import get_tanks, add_refill
from datetime import date

class RefillView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.label = ctk.CTkLabel(self, text="Fuel Refill Management", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, padx=20, pady=20)

        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")

        # Date
        ctk.CTkLabel(self.form_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, padx=10, pady=10, sticky="e")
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

        # Quantity
        ctk.CTkLabel(self.form_frame, text="Quantity Received (L):").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.qty_entry = ctk.CTkEntry(self.form_frame)
        self.qty_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        # Invoice
        ctk.CTkLabel(self.form_frame, text="Invoice Number:").grid(row=3, column=0, padx=10, pady=10, sticky="e")
        self.invoice_entry = ctk.CTkEntry(self.form_frame)
        self.invoice_entry.grid(row=3, column=1, padx=10, pady=10, sticky="w")

        # Supplier
        ctk.CTkLabel(self.form_frame, text="Supplier Name:").grid(row=4, column=0, padx=10, pady=10, sticky="e")
        self.supplier_entry = ctk.CTkEntry(self.form_frame)
        self.supplier_entry.grid(row=4, column=1, padx=10, pady=10, sticky="w")

        self.save_button = ctk.CTkButton(self.form_frame, text="Save Refill", command=self.save_refill)
        self.save_button.grid(row=5, column=0, columnspan=2, padx=10, pady=20)

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=2, column=0, padx=20, pady=10)

    def save_refill(self):
        try:
            d = self.date_entry.get()
            t = self.tank_var.get()
            q = float(self.qty_entry.get())
            inv = self.invoice_entry.get()
            sup = self.supplier_entry.get()

            success, message = add_refill(d, t, q, inv, sup)
            if success:
                self.status_label.configure(text=message, text_color="green")
                self.qty_entry.delete(0, 'end')
                self.invoice_entry.delete(0, 'end')
                self.supplier_entry.delete(0, 'end')
            else:
                self.status_label.configure(text=message, text_color="red")
        except ValueError:
            self.status_label.configure(text="Invalid quantity. Please enter a number.", text_color="red")
