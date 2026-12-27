import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("prices.db")


# 1. Create the table and add sample fares without overwriting your edits.
def setup_database():
    ticket_prices = {"london": 799, "paris": 899, "tokyo": 1420, "sydney": 2999}

    with sqlite3.connect(DB) as connection:
        cursor = connection.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS prices (city TEXT PRIMARY KEY, price REAL)")

        for city, price in ticket_prices.items():
            cursor.execute("INSERT OR IGNORE INTO prices VALUES (?, ?)", (city, price))


# 6a. Read a fare from SQLite.
def get_ticket_price_tool(city):
    with sqlite3.connect(DB) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT price FROM prices WHERE city = ?", (city.strip().lower(),))
        row = cursor.fetchone()

    if row is None:
        return f"No price available for {city}."
    return f"A return ticket to {city} costs ${row[0]:.2f}."


# 6b. Insert a new city or update its existing fare.
def set_ticket_price_tool(city, price):
    if type(price) not in (int, float) or not 0 < price < float("inf"):
        return "The price must be a positive number. No changes made."

    with sqlite3.connect(DB) as connection:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO prices (city, price) VALUES (?, ?)
            ON CONFLICT(city) DO UPDATE SET price = excluded.price
        """, (city.strip().lower(), price))

    return f"Updated the return ticket price for {city} to ${price:.2f}."


# 4. The model sees these descriptions. Python runs the functions above.
get_price_schema = {
    "name": "get_ticket_price_tool",
    "description": "Look up the return ticket price in USD for a destination.",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "Destination city in English"}
        },
        "required": ["city"],
        "additionalProperties": False
    }
}

set_price_schema = {
    "name": "set_ticket_price_tool",
    "description": "Set a return fare only when the user explicitly requests a change and gives a price.",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "Destination city in English"},
            "price": {"type": "number", "description": "New positive price in USD"}
        },
        "required": ["city", "price"],
        "additionalProperties": False
    }
}

tools = [
    {"type": "function", "function": get_price_schema},
    {"type": "function", "function": set_price_schema}
]
