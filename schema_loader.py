SCHEMA_DOCS = [
    {
        "id": "customers",
        "text": """Table: customers
Columns:
- id (INTEGER, PRIMARY KEY): Unique customer identifier
- name (VARCHAR 80): Customer full name
- email (VARCHAR 120): Email address, unique
- phone (VARCHAR 20): Phone number
Relationships:
- One Customer → Many Orders
- Join via: orders.customer_id = customers.id"""
    },


    {
        "id": "flowers",
        "text": """Table: flowers
Columns:
- id (INTEGER, PRIMARY KEY): Unique flower identifier
- name (VARCHAR 80): Flower name
- quantity (INTEGER): Current stock quantity
- price (FLOAT): Price per unit
Relationships:
- One Flower → Many Orders
- Join via: orders.flower_id = flowers.id"""
    },


    {
        "id": "orders",
        "text": """Table: orders
Columns:
- id (INTEGER, PRIMARY KEY): Unique order identifier
- customer_id (INTEGER, FOREIGN KEY → customers.id)
- flower_id (INTEGER, FOREIGN KEY → flowers.id)
- quantity (INTEGER): Units ordered
- total_price (FLOAT): Amount paid
- order_date (DATETIME): When order was placed
- status (VARCHAR 20): values: 'completed', 'pending'
Relationships:
- Many Orders → One Customer
- Many Orders → One Flower
- Join via: orders.customer_id = customers.id AND orders.flower_id = flowers.id"""
    }

]

def get_all_schemas():
    return SCHEMA_DOCS


if __name__ == "__main__":
    print(f"Total tables: {len(SCHEMA_DOCS)}")
    for doc in SCHEMA_DOCS:
        print(f"\n── {doc['id']} ──")
        print(doc["text"])