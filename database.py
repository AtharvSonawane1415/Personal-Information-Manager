import sqlite3
import os
from datetime import date

DB_NAME = "petrol_pump.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Create Tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Tanks (
        tank_id INTEGER PRIMARY KEY AUTOINCREMENT,
        tank_name TEXT UNIQUE NOT NULL,
        fuel_type TEXT NOT NULL,
        capacity REAL NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Nozzles (
        nozzle_id INTEGER PRIMARY KEY,
        tank_id INTEGER,
        FOREIGN KEY (tank_id) REFERENCES Tanks (tank_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Daily_Readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        nozzle_id INTEGER,
        opening_reading REAL NOT NULL,
        closing_reading REAL NOT NULL,
        sale_liters REAL NOT NULL,
        FOREIGN KEY (nozzle_id) REFERENCES Nozzles (nozzle_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Tank_Levels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        tank_name TEXT NOT NULL,
        expected_level REAL NOT NULL,
        actual_level REAL,
        variance REAL,
        FOREIGN KEY (tank_name) REFERENCES Tanks (tank_name)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Fuel_Receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        tank_name TEXT NOT NULL,
        quantity_received REAL NOT NULL,
        invoice_no TEXT NOT NULL,
        supplier_name TEXT NOT NULL,
        FOREIGN KEY (tank_name) REFERENCES Tanks (tank_name)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Fuel_Prices (
        fuel_type TEXT PRIMARY KEY,
        price_per_liter REAL NOT NULL
    )
    """)

    # Seed Initial Data if empty
    cursor.execute("SELECT COUNT(*) FROM Tanks")
    if cursor.fetchone()[0] == 0:
        tanks_data = [
            ("A Tank", "Petrol", 20000),
            ("B Tank", "Petrol", 20000),
            ("C Tank", "Petrol", 20000),
            ("Speed Tank", "Speed Petrol", 20000),
            ("H.S.D Tank", "Diesel", 20000)
        ]
        cursor.executemany("INSERT INTO Tanks (tank_name, fuel_type, capacity) VALUES (?, ?, ?)", tanks_data)

        nozzles_map = {
            "A Tank": [1, 2, 3, 4, 5, 7, 10, 12],
            "B Tank": [13, 15, 17, 19],
            "C Tank": [29, 30, 31, 32, 33, 34, 35, 36],
            "Speed Tank": [6, 8, 9, 11, 16, 20, 24, 28],
            "H.S.D Tank": [14, 18, 22, 23]
        }
        for tank_name, nozzles in nozzles_map.items():
            cursor.execute("SELECT tank_id FROM Tanks WHERE tank_name = ?", (tank_name,))
            tank_id = cursor.fetchone()[0]
            for n_id in nozzles:
                cursor.execute("INSERT INTO Nozzles (nozzle_id, tank_id) VALUES (?, ?)", (n_id, tank_id))

        prices_data = [
            ("Petrol", 100.0),
            ("Speed Petrol", 110.0),
            ("Diesel", 90.0)
        ]
        cursor.executemany("INSERT INTO Fuel_Prices (fuel_type, price_per_liter) VALUES (?, ?)", prices_data)

        today_iso = date.today().isoformat()
        for tank_name in nozzles_map.keys():
            cursor.execute("INSERT INTO Tank_Levels (date, tank_name, expected_level, actual_level, variance) VALUES (?, ?, ?, ?, ?)",
                           (today_iso, tank_name, 15000.0, 15000.0, 0.0))

    conn.commit()
    conn.close()

def get_fuel_prices():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT fuel_type, price_per_liter FROM Fuel_Prices")
    prices = {row[0]: row[1] for row in cursor.fetchall()}
    conn.close()
    return prices

def update_fuel_price(fuel_type, price):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE Fuel_Prices SET price_per_liter = ? WHERE fuel_type = ?", (price, fuel_type))
    conn.commit()
    conn.close()

def get_tanks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT tank_id, tank_name, fuel_type, capacity FROM Tanks")
    tanks = cursor.fetchall()
    conn.close()
    return tanks

def get_current_level(tank_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT actual_level, expected_level FROM Tank_Levels
        WHERE tank_name = ?
        ORDER BY date DESC LIMIT 1
    """, (tank_name,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return row[0] if row[0] is not None else row[1]
    return 0.0

def add_refill(refill_date, tank_name, quantity, invoice_no, supplier_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT capacity FROM Tanks WHERE tank_name = ?", (tank_name,))
    capacity = cursor.fetchone()[0]
    current_level = get_current_level(tank_name)

    if current_level + quantity > capacity:
        conn.close()
        return False, f"Capacity Exceeded by {current_level + quantity - capacity:.2f} Liters"

    cursor.execute("""
        INSERT INTO Fuel_Receipts (date, tank_name, quantity_received, invoice_no, supplier_name)
        VALUES (?, ?, ?, ?, ?)
    """, (refill_date, tank_name, quantity, invoice_no, supplier_name))

    cursor.execute("SELECT id, expected_level, actual_level FROM Tank_Levels WHERE date = ? AND tank_name = ?", (refill_date, tank_name))
    row = cursor.fetchone()
    if row:
        new_expected = row[1] + quantity
        new_actual = (row[2] + quantity) if row[2] is not None else None
        cursor.execute("UPDATE Tank_Levels SET expected_level = ?, actual_level = ? WHERE id = ?", (new_expected, new_actual, row[0]))
    else:
        prev_level = get_current_level(tank_name)
        cursor.execute("INSERT INTO Tank_Levels (date, tank_name, expected_level, actual_level) VALUES (?, ?, ?, ?)",
                       (refill_date, tank_name, prev_level + quantity, prev_level + quantity))

    conn.commit()
    conn.close()
    return True, "Refill added successfully"

def get_nozzles_by_tank():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.tank_name, n.nozzle_id
        FROM Nozzles n
        JOIN Tanks t ON n.tank_id = t.tank_id
        ORDER BY t.tank_name, n.nozzle_id
    """)
    rows = cursor.fetchall()
    conn.close()

    data = {}
    for tank_name, nozzle_id in rows:
        if tank_name not in data:
            data[tank_name] = []
        data[tank_name].append(nozzle_id)
    return data

def get_last_readings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT nozzle_id, closing_reading FROM Daily_Readings dr1
        WHERE date = (SELECT MAX(date) FROM Daily_Readings dr2 WHERE dr2.nozzle_id = dr1.nozzle_id)
    """)
    rows = cursor.fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}

def save_readings(reading_date, readings):
    conn = get_connection()
    cursor = conn.cursor()
    tank_sales = {}

    for nozzle_id, opening, closing, sale in readings:
        cursor.execute("""
            INSERT INTO Daily_Readings (date, nozzle_id, opening_reading, closing_reading, sale_liters)
            VALUES (?, ?, ?, ?, ?)
        """, (reading_date, nozzle_id, opening, closing, sale))

        cursor.execute("""
            SELECT t.tank_name FROM Tanks t
            JOIN Nozzles n ON t.tank_id = n.tank_id
            WHERE n.nozzle_id = ?
        """, (nozzle_id,))
        tank_name = cursor.fetchone()[0]
        tank_sales[tank_name] = tank_sales.get(tank_name, 0.0) + sale

    for tank_name, total_sale in tank_sales.items():
        cursor.execute("SELECT id, expected_level, actual_level FROM Tank_Levels WHERE date = ? AND tank_name = ?", (reading_date, tank_name))
        row = cursor.fetchone()
        if row:
            new_expected = row[1] - total_sale
            new_actual = (row[2] - total_sale) if row[2] is not None else None
            cursor.execute("UPDATE Tank_Levels SET expected_level = ?, actual_level = ? WHERE id = ?", (new_expected, new_actual, row[0]))
        else:
            prev_level = get_current_level(tank_name)
            cursor.execute("INSERT INTO Tank_Levels (date, tank_name, expected_level, actual_level) VALUES (?, ?, ?, ?)",
                           (reading_date, tank_name, prev_level - total_sale, prev_level - total_sale))

    conn.commit()
    conn.close()
    return True, "Readings saved successfully"

def get_tank_levels(levels_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT tank_name, expected_level, actual_level, variance FROM Tank_Levels WHERE date = ?", (levels_date,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def save_dip(dip_date, tank_name, actual_level):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, expected_level FROM Tank_Levels WHERE date = ? AND tank_name = ?", (dip_date, tank_name))
    row = cursor.fetchone()

    if row:
        expected = row[1]
        variance = actual_level - expected
        cursor.execute("UPDATE Tank_Levels SET actual_level = ?, variance = ? WHERE id = ?", (actual_level, variance, row[0]))
    else:
        prev_expected = get_current_level(tank_name)
        variance = actual_level - prev_expected
        cursor.execute("INSERT INTO Tank_Levels (date, tank_name, expected_level, actual_level, variance) VALUES (?, ?, ?, ?, ?)",
                       (dip_date, tank_name, prev_expected, actual_level, variance))

    conn.commit()
    conn.close()
    return True, "Dip entry saved successfully"

def get_dashboard_data():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.tank_name, t.fuel_type, t.capacity, tl.expected_level, tl.actual_level, tl.variance
        FROM Tanks t
        LEFT JOIN Tank_Levels tl ON t.tank_name = tl.tank_name
        WHERE tl.date = (SELECT MAX(date) FROM Tank_Levels tl2 WHERE tl2.tank_name = t.tank_name)
    """)
    tanks_info = cursor.fetchall()

    today_iso = date.today().isoformat()
    cursor.execute("SELECT SUM(sale_liters) FROM Daily_Readings WHERE date = ?", (today_iso,))
    today_sales = cursor.fetchone()[0] or 0.0

    cursor.execute("SELECT date, tank_name, quantity_received FROM Fuel_Receipts ORDER BY date DESC, id DESC LIMIT 1")
    last_refill = cursor.fetchone()

    conn.close()
    return {
        "tanks": tanks_info,
        "today_sales": today_sales,
        "last_refill": last_refill
    }

def get_sales_trend():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT date, SUM(sale_liters) FROM Daily_Readings GROUP BY date ORDER BY date LIMIT 30")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_monthly_sales():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT SUBSTR(date, 1, 7) as month, SUM(sale_liters) FROM Daily_Readings GROUP BY month ORDER BY month LIMIT 12")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_tank_wise_consumption():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.tank_name, SUM(dr.sale_liters)
        FROM Daily_Readings dr
        JOIN Nozzles n ON dr.nozzle_id = n.nozzle_id
        JOIN Tanks t ON n.tank_id = t.tank_id
        GROUP BY t.tank_name
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_gain_loss_analysis():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT tank_name, SUM(variance) FROM Tank_Levels GROUP BY tank_name")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_daily_report_data(report_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT tl.date, tl.tank_name, tl.expected_level, tl.actual_level, tl.variance,
               COALESCE((SELECT SUM(quantity_received) FROM Fuel_Receipts fr WHERE fr.date = tl.date AND fr.tank_name = tl.tank_name), 0) as received,
               COALESCE((SELECT SUM(dr.sale_liters) FROM Daily_Readings dr
                JOIN Nozzles n ON dr.nozzle_id = n.nozzle_id
                JOIN Tanks t ON n.tank_id = t.tank_id
                WHERE dr.date = tl.date AND t.tank_name = tl.tank_name), 0) as sales,
               t.fuel_type
        FROM Tank_Levels tl
        JOIN Tanks t ON tl.tank_name = t.tank_name
        WHERE tl.date = ?
    """, (report_date,))
    rows = cursor.fetchall()

    prices = get_fuel_prices()
    data_with_amount = []
    for row in rows:
        r = list(row)
        sale_liters = r[6]
        fuel_type = r[7]
        price = prices.get(fuel_type, 0.0)
        amount = sale_liters * price
        r.append(amount)
        data_with_amount.append(tuple(r))

    conn.close()
    return data_with_amount

def get_monthly_report_data(year_month):
    conn = get_connection()
    cursor = conn.cursor()
    pattern = f"{year_month}%"
    cursor.execute("""
        SELECT tl.date, tl.tank_name, tl.expected_level, tl.actual_level, tl.variance, t.fuel_type
        FROM Tank_Levels tl
        JOIN Tanks t ON tl.tank_name = t.tank_name
        WHERE tl.date LIKE ?
        ORDER BY tl.date, tl.tank_name
    """, (pattern,))
    rows = cursor.fetchall()

    prices = get_fuel_prices()
    data_with_amount = []
    for row in rows:
        r = list(row)
        # For monthly report, sales isn't directly in this query,
        # let's add sales calculation here too
        cursor.execute("""
            SELECT SUM(dr.sale_liters) FROM Daily_Readings dr
            JOIN Nozzles n ON dr.nozzle_id = n.nozzle_id
            JOIN Tanks t ON n.tank_id = t.tank_id
            WHERE dr.date = ? AND t.tank_name = ?
        """, (r[0], r[1]))
        sales = cursor.fetchone()[0] or 0.0
        r.append(sales)

        fuel_type = r[5]
        price = prices.get(fuel_type, 0.0)
        amount = sales * price
        r.append(amount)
        data_with_amount.append(tuple(r))

    conn.close()
    return data_with_amount

if __name__ == "__main__":
    init_db()
    print("Database initialized and seeded.")
