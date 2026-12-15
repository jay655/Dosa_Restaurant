"""Initialize db.sqlite from the midterm order file in one transaction."""
from decimal import Decimal

from database import ROOT, transaction
from restaurant import build_customers, build_items, format_phone, read_orders

SCHEMA = (
    """CREATE TABLE customers (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL UNIQUE)""",
    """CREATE TABLE items (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
        cents INTEGER NOT NULL CHECK(cents >= 0))""",
    """CREATE TABLE orders (
        id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
        timestamp INTEGER NOT NULL, notes TEXT NOT NULL)""",
    """CREATE TABLE order_items (
        order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
        position INTEGER NOT NULL, item_id INTEGER NOT NULL REFERENCES items(id),
        cents INTEGER NOT NULL CHECK(cents >= 0), PRIMARY KEY(order_id, position))""",
    "CREATE INDEX orders_customer ON orders(customer_id)",
    "CREATE INDEX lines_item ON order_items(item_id)",
)


def cents(price):
    value = Decimal(str(price)) * 100
    if value != value.to_integral_value() or value < 0:
        raise ValueError("Prices must be nonnegative whole cents.")
    return int(value)


def main():
    with transaction(write=True) as conn:
        if conn.execute("PRAGMA user_version").fetchone()[0] == 1:
            print("Database already initialized.")
            return
        orders = read_orders(ROOT / "example_orders.json")
        for statement in SCHEMA:
            conn.execute(statement)
        customers = build_customers(orders)
        items = build_items(orders)
        conn.executemany("INSERT INTO customers(phone, name) VALUES (?, ?)", customers.items())
        conn.executemany("INSERT INTO items(name, cents) VALUES (?, ?)",
                         ((name, cents(item["price"])) for name, item in items.items()))
        people = dict(conn.execute("SELECT phone, id FROM customers"))
        menu = dict(conn.execute("SELECT name, id FROM items"))
        for order in orders:
            customer_id = people[format_phone(order["phone"])]
            order_id = conn.execute(
                "INSERT INTO orders(customer_id, timestamp, notes) VALUES (?, ?, ?)",
                (customer_id, order["timestamp"], order["notes"]),
            ).lastrowid
            conn.executemany(
                "INSERT INTO order_items VALUES (?, ?, ?, ?)",
                ((order_id, pos, menu[item["name"]], cents(item["price"]))
                 for pos, item in enumerate(order["items"])),
            )
        conn.execute("PRAGMA user_version = 1")
    print(f"Imported {len(customers)} customers, {len(items)} items and {len(orders)} orders.")


if __name__ == "__main__":
    main()
