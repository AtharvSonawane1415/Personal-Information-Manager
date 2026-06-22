import customtkinter as ctk
from database import get_dashboard_data, get_sales_trend, get_monthly_sales, get_tank_wise_consumption, get_gain_loss_analysis
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.label = ctk.CTkLabel(self, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold"))
        self.label.grid(row=0, column=0, columnspan=4, padx=20, pady=20)

        self.load_data()

    def load_data(self):
        data = get_dashboard_data()

        # Summary Stats
        stats_frame = ctk.CTkFrame(self)
        stats_frame.grid(row=1, column=0, columnspan=4, padx=20, pady=10, sticky="nsew")
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(stats_frame, text=f"Today's Sales: {data['today_sales']:.2f} L", font=ctk.CTkFont(size=16)).grid(row=0, column=0, padx=20, pady=10)

        refill_text = "No refills yet"
        if data['last_refill']:
            refill_text = f"Last Refill: {data['last_refill'][2]}L ({data['last_refill'][1]}) on {data['last_refill'][0]}"
        ctk.CTkLabel(stats_frame, text=refill_text, font=ctk.CTkFont(size=16)).grid(row=0, column=1, padx=20, pady=10)

        # Tank Gauges
        row = 2
        col = 0
        for tank in data['tanks']:
            name, ftype, cap, exp, act, var = tank
            level = act if act is not None else exp
            perc = (level / cap) * 100

            tank_frame = ctk.CTkFrame(self, border_width=2)
            tank_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            ctk.CTkLabel(tank_frame, text=name, font=ctk.CTkFont(weight="bold")).pack(pady=5)
            ctk.CTkLabel(tank_frame, text=ftype).pack()

            progress = ctk.CTkProgressBar(tank_frame)
            progress.set(level / cap)
            progress.pack(padx=10, pady=5)

            ctk.CTkLabel(tank_frame, text=f"{level:.0f} / {cap:.0f} L ({perc:.1f}%)").pack()

            if var is not None:
                color = "green" if var >= 0 else "red"
                var_text = f"Gain: +{var:.2f}L" if var > 0 else (f"Loss: {var:.2f}L" if var < 0 else "Perfect Match")
                ctk.CTkLabel(tank_frame, text=var_text, text_color=color).pack()

            if level < 3000:
                ctk.CTkLabel(tank_frame, text="⚠ Low Fuel Alert", text_color="orange").pack()

            col += 1
            if col > 3:
                col = 0
                row += 1

        # Graphs Section
        row += 1
        graphs_frame = ctk.CTkFrame(self)
        graphs_frame.grid(row=row, column=0, columnspan=4, padx=20, pady=20, sticky="nsew")
        graphs_frame.grid_columnconfigure((0, 1), weight=1)

        self.plot_sales_trend(graphs_frame, 0, 0, "Daily Sales Trend", get_sales_trend)
        self.plot_sales_trend(graphs_frame, 0, 1, "Monthly Sales Trend", get_monthly_sales)
        self.plot_bar_chart(graphs_frame, 1, 0, "Tank-wise Consumption", get_tank_wise_consumption)
        self.plot_bar_chart(graphs_frame, 1, 1, "Gain/Loss Analysis", get_gain_loss_analysis)

    def plot_sales_trend(self, frame, r, c, title, data_func):
        data = data_func()
        if not data:
            ctk.CTkLabel(frame, text=f"No data for {title}").grid(row=r, column=c, padx=10, pady=10)
            return

        dates = [str(row[0]) for row in data]
        sales = [row[1] for row in data]

        fig, ax = plt.subplots(figsize=(5, 3))
        ax.plot(dates, sales, marker='o', linestyle='-', color='b')
        ax.set_title(title)
        plt.xticks(rotation=45, fontsize=8)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().grid(row=r, column=c, padx=10, pady=10, sticky="nsew")

    def plot_bar_chart(self, frame, r, c, title, data_func):
        data = data_func()
        if not data:
            ctk.CTkLabel(frame, text=f"No data for {title}").grid(row=r, column=c, padx=10, pady=10)
            return

        labels = [str(row[0]) for row in data]
        values = [row[1] for row in data]

        fig, ax = plt.subplots(figsize=(5, 3))
        colors = ['green' if v >= 0 else 'red' for v in values] if "Gain/Loss" in title else 'skyblue'
        ax.bar(labels, values, color=colors)
        ax.set_title(title)
        plt.xticks(rotation=45, fontsize=8)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
