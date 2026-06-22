import customtkinter as ctk
from database import get_nozzles_by_tank, get_last_readings, save_readings
from datetime import date

class ReadingsView(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.label = ctk.CTkLabel(self, text="Daily Nozzle Readings", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, columnspan=4, padx=20, pady=20)

        # Date Entry
        ctk.CTkLabel(self, text="Date:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.date_entry = ctk.CTkEntry(self)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        self.nozzles_data = get_nozzles_by_tank()
        self.last_readings = get_last_readings()
        self.entries = {} # nozzle_id -> (opening_entry, closing_entry, sale_label)

        row = 2
        for tank_name, nozzles in self.nozzles_data.items():
            ctk.CTkLabel(self, text=f"--- {tank_name} ---", font=ctk.CTkFont(weight="bold")).grid(row=row, column=0, columnspan=4, pady=(20, 5))
            row += 1

            ctk.CTkLabel(self, text="Nozzle").grid(row=row, column=0)
            ctk.CTkLabel(self, text="Opening").grid(row=row, column=1)
            ctk.CTkLabel(self, text="Closing").grid(row=row, column=2)
            ctk.CTkLabel(self, text="Sale (L)").grid(row=row, column=3)
            row += 1

            for n_id in nozzles:
                ctk.CTkLabel(self, text=f"N-{n_id}").grid(row=row, column=0, padx=5, pady=5)

                opening_val = self.last_readings.get(n_id, 0.0)
                op_entry = ctk.CTkEntry(self, width=100)
                op_entry.insert(0, str(opening_val))
                op_entry.grid(row=row, column=1, padx=5, pady=5)

                cl_entry = ctk.CTkEntry(self, width=100)
                cl_entry.grid(row=row, column=2, padx=5, pady=5)

                sale_lbl = ctk.CTkLabel(self, text="0.00")
                sale_lbl.grid(row=row, column=3, padx=5, pady=5)

                self.entries[n_id] = (op_entry, cl_entry, sale_lbl)

                # Bind events to update sale label
                cl_entry.bind("<KeyRelease>", lambda e, nid=n_id: self.update_sale(nid))
                op_entry.bind("<KeyRelease>", lambda e, nid=n_id: self.update_sale(nid))

                row += 1

        self.save_button = ctk.CTkButton(self, text="Save All Readings", command=self.save_all)
        self.save_button.grid(row=row, column=0, columnspan=4, pady=20)

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=row+1, column=0, columnspan=4, pady=10)

    def update_sale(self, nid):
        op_entry, cl_entry, sale_lbl = self.entries[nid]
        try:
            op = float(op_entry.get())
            cl = float(cl_entry.get())
            sale = cl - op
            sale_lbl.configure(text=f"{sale:.2f}")
        except ValueError:
            sale_lbl.configure(text="0.00")

    def save_all(self):
        readings_to_save = []
        d = self.date_entry.get()
        try:
            for nid, (op_e, cl_e, sale_l) in self.entries.items():
                if cl_e.get(): # Only save if closing is entered
                    op = float(op_e.get())
                    cl = float(cl_e.get())
                    sale = cl - op
                    if sale < 0:
                        raise ValueError(f"Closing reading for N-{nid} is less than opening.")
                    readings_to_save.append((nid, op, cl, sale))

            if not readings_to_save:
                self.status_label.configure(text="No readings entered.", text_color="orange")
                return

            success, msg = save_readings(d, readings_to_save)
            self.status_label.configure(text=msg, text_color="green" if success else "red")
        except ValueError as e:
            self.status_label.configure(text=str(e), text_color="red")
