"""Dosa restaurant REST API. Run init_db.py before starting the server."""
import sqlite3
from decimal import Decimal
from typing import Annotated

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StringConstraints, field_validator

from database import transaction
from init_db import cents
from restaurant import format_phone

app = FastAPI(title="Dosa Restaurant API")
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
PositiveId = Annotated[int, Field(gt=0, le=2**63 - 1)]


class Customer(BaseModel):
    name: Name
    phone: str

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, phone):
        if any(char not in "0123456789 ()-." for char in phone):
            raise ValueError("Use a ten-digit phone number.")
        return format_phone(phone)


class Item(BaseModel):
    name: Name
    price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class Order(BaseModel):
    customer_id: PositiveId
    timestamp: int = Field(ge=0, le=2**63 - 1)
    notes: str = ""
    item_ids: list[PositiveId] = Field(min_length=1)


@app.exception_handler(sqlite3.IntegrityError)
async def conflict(request, exc):
    return JSONResponse(status_code=409, content={"detail": "Duplicate value or record still in use."})


def record(conn, table, record_id):
    # Table names come exclusively from the route implementations.
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,)).fetchone()
    if row is None:
        raise HTTPException(404, f"No record with ID {record_id} in {table}.")
    return dict(row)


def remove(table, record_id):
    with transaction(write=True) as conn:
        record(conn, table, record_id)
        conn.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
    return Response(status_code=204)


def item_view(conn, item_id):
    item = record(conn, "items", item_id)
    item["price"] = item.pop("cents") / 100
    return item


@app.post("/customers", status_code=201)
def create_customer(body: Customer):
    with transaction(write=True) as conn:
        row = conn.execute("INSERT INTO customers(name, phone) VALUES (?, ?)", (body.name, body.phone))
        return record(conn, "customers", row.lastrowid)


@app.get("/customers/{id}")
def get_customer(id: PositiveId):
    with transaction() as conn:
        return record(conn, "customers", id)


@app.put("/customers/{id}")
def update_customer(id: PositiveId, body: Customer):
    with transaction(write=True) as conn:
        record(conn, "customers", id)
        conn.execute("UPDATE customers SET name=?, phone=? WHERE id=?", (body.name, body.phone, id))
        return record(conn, "customers", id)


@app.delete("/customers/{id}", status_code=204)
def delete_customer(id: PositiveId):
    return remove("customers", id)


@app.post("/items", status_code=201)
def create_item(body: Item):
    with transaction(write=True) as conn:
        row = conn.execute("INSERT INTO items(name, cents) VALUES (?, ?)", (body.name, cents(body.price)))
        return item_view(conn, row.lastrowid)


@app.get("/items/{id}")
def get_item(id: PositiveId):
    with transaction() as conn:
        return item_view(conn, id)


@app.put("/items/{id}")
def update_item(id: PositiveId, body: Item):
    with transaction(write=True) as conn:
        record(conn, "items", id)
        conn.execute("UPDATE items SET name=?, cents=? WHERE id=?", (body.name, cents(body.price), id))
        return item_view(conn, id)


@app.delete("/items/{id}", status_code=204)
def delete_item(id: PositiveId):
    return remove("items", id)


def order_view(conn, order_id):
    order = record(conn, "orders", order_id)
    rows = conn.execute(
        """SELECT i.id AS item_id, i.name, l.cents
           FROM order_items l JOIN items i ON i.id = l.item_id
           WHERE l.order_id = ? ORDER BY l.position""", (order_id,),
    )
    order["items"] = [
        {"item_id": row["item_id"], "name": row["name"], "price": row["cents"] / 100}
        for row in rows
    ]
    return order


def save_order(body, order_id=None):
    with transaction(write=True) as conn:
        values = (body.customer_id, body.timestamp, body.notes)
        record(conn, "customers", body.customer_id)
        if order_id is None:
            order_id = conn.execute(
                "INSERT INTO orders(customer_id, timestamp, notes) VALUES (?, ?, ?)", values,
            ).lastrowid
        else:
            record(conn, "orders", order_id)
            conn.execute("UPDATE orders SET customer_id=?, timestamp=?, notes=? WHERE id=?",
                         (*values, order_id))
            conn.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
        for position, item_id in enumerate(body.item_ids):
            item = record(conn, "items", item_id)
            conn.execute("INSERT INTO order_items VALUES (?, ?, ?, ?)",
                         (order_id, position, item_id, item["cents"]))
        return order_view(conn, order_id)


@app.post("/orders", status_code=201)
def create_order(body: Order):
    return save_order(body)


@app.get("/orders/{id}")
def get_order(id: PositiveId):
    with transaction() as conn:
        return order_view(conn, id)


@app.put("/orders/{id}")
def update_order(id: PositiveId, body: Order):
    return save_order(body, id)


@app.delete("/orders/{id}", status_code=204)
def delete_order(id: PositiveId):
    return remove("orders", id)
