# Dosa Restaurant REST API

**Name:** Jay Mehta  
**UCID:** jm2735  
**Course:** IS601 – Python for Web API Development

## Project Description

This project extends my midterm Dosa Restaurant application by
implementing a REST API using FastAPI and SQLite. The application
allows users to create, retrieve, update and delete customers,
menu items and restaurant orders.

## Technologies Used

- Python
- FastAPI
- SQLite
- Uvicorn
- Pydantic

## Project Structure

| File | Description |
|------|-------------|
| main.py | Implements REST API endpoints |
| database.py | Manages database connections and transactions |
| init_db.py | Creates and initializes the SQLite database |
| restaurant.py | Contains reusable midterm functions |
| example_orders.json | Original restaurant order dataset |
| requirements.txt | Required Python packages |

## Database Design

The SQLite database consists of four related tables.

- customers – Stores customer names and phone numbers.
- items – Stores menu items and prices.
- orders – Stores customer orders, timestamps and notes.
- order_items – Associates individual menu items with orders.

Primary and foreign keys maintain relationships between tables.

## Installation

Clone the repository.

```bash
git clone https://github.com/jay655/Dosa_Restaurant.git
cd Dosa_Restaurant
```

Create a virtual environment.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the required packages.

```powershell
python -m pip install -r requirements.txt
```

## Initialize the Database

```powershell
python init_db.py
```

This creates db.sqlite and imports the original order dataset.

- 30 customers
- 19 menu items
- 10,000 orders

## Run the Application

```powershell
python -m uvicorn main:app --reload
```

Open the interactive API documentation in your browser.

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /customers | Create a customer |
| GET | /customers/{id} | Retrieve a customer |
| PUT | /customers/{id} | Update a customer |
| DELETE | /customers/{id} | Delete a customer |
| POST | /items | Create an item |
| GET | /items/{id} | Retrieve an item |
| PUT | /items/{id} | Update an item |
| DELETE | /items/{id} | Delete an item |
| POST | /orders | Create an order |
| GET | /orders/{id} | Retrieve an order |
| PUT | /orders/{id} | Update an order |
| DELETE | /orders/{id} | Delete an order |

## Testing

The API can be tested using Swagger UI.

Example requests:

- http://127.0.0.1:8000/customers/1
- http://127.0.0.1:8000/items/1
- http://127.0.0.1:8000/orders/1

## Midterm Functionality

The original midterm script can also be executed using:

```powershell
python restaurant.py example_orders.json
```

This generates customers.json and items.json.