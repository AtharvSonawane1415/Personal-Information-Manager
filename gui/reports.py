import customtkinter as ctk
from database import get_daily_report_data, get_monthly_report_data
from datetime import date
import pandas as pd
import os

class ReportsView(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.label = ctk.CTkLabel(self, text="Reports & Exports", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.grid(row=0, column=0, padx=20, pady=20)

        # Selection frame
        self.select_frame = ctk.CTkFrame(self)
        self.select_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        ctk.CTkLabel(self.select_frame, text="Select Date:").grid(row=0, column=0, padx=10, pady=10)
        self.date_entry = ctk.CTkEntry(self.select_frame)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=0, column=1, padx=10, pady=10)

        self.daily_btn = ctk.CTkButton(self.select_frame, text="Generate Daily Report", command=self.generate_daily)
        self.daily_btn.grid(row=0, column=2, padx=10, pady=10)

        ctk.CTkLabel(self.select_frame, text="Month (YYYY-MM):").grid(row=1, column=0, padx=10, pady=10)
        self.month_entry = ctk.CTkEntry(self.select_frame)
        self.month_entry.insert(0, date.today().strftime("%Y-%m"))
        self.month_entry.grid(row=1, column=1, padx=10, pady=10)

        self.monthly_btn = ctk.CTkButton(self.select_frame, text="Generate Monthly Report", command=self.generate_monthly)
        self.monthly_btn.grid(row=1, column=2, padx=10, pady=10)

        # Results area
        self.results_frame = ctk.CTkFrame(self)
        self.results_frame.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")

        self.status_label = ctk.CTkLabel(self, text="")
        self.status_label.grid(row=3, column=0, pady=10)

    def display_report(self, df, title):
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self.results_frame, text=title, font=ctk.CTkFont(weight="bold")).pack(pady=10)

        text_box = ctk.CTkTextbox(self.results_frame, height=300, width=900)
        text_box.pack(padx=10, pady=10)
        text_box.insert("0.0", df.to_string(index=False))
        text_box.configure(state="disabled")

        export_frame = ctk.CTkFrame(self.results_frame)
        export_frame.pack(pady=10)

        ctk.CTkButton(export_frame, text="Export to CSV", command=lambda: self.export(df, "csv")).grid(row=0, column=0, padx=5)
        ctk.CTkButton(export_frame, text="Export to Excel", command=lambda: self.export(df, "xlsx")).grid(row=0, column=1, padx=5)

    def generate_daily(self):
        d = self.date_entry.get()
        data = get_daily_report_data(d)
        if not data:
            self.status_label.configure(text="No data found for this date.", text_color="orange")
            return

        # columns from get_daily_report_data:
        # tl.date, tl.tank_name, tl.expected_level, tl.actual_level, tl.variance, received, sales, fuel_type, amount
        df = pd.DataFrame(data, columns=["Date", "Tank Name", "Expected", "Actual", "Variance", "Received", "Sales (L)", "Type", "Amount (Rs)"])
        self.display_report(df, f"Daily Report for {d}")

    def generate_monthly(self):
        m = self.month_entry.get()
        data = get_monthly_report_data(m)
        if not data:
            self.status_label.configure(text="No data found for this month.", text_color="orange")
            return

        # columns from get_monthly_report_data:
        # tl.date, tl.tank_name, tl.expected_level, tl.actual_level, tl.variance, fuel_type, sales, amount
        df = pd.DataFrame(data, columns=["Date", "Tank Name", "Expected", "Actual", "Variance", "Type", "Sales (L)", "Amount (Rs)"])
        self.display_report(df, f"Monthly Report for {m}")

    def export(self, df, fmt):
        filename = f"report_{date.today().isoformat()}.{fmt}"
        try:
            if fmt == "csv":
                df.to_csv(filename, index=False)
            else:
                df.to_excel(filename, index=False)
            self.status_label.configure(text=f"Exported to {filename}", text_color="green")
        except Exception as e:
            self.status_label.configure(text=f"Export failed: {e}", text_color="red")
