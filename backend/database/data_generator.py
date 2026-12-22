
import os
import random
from datetime import datetime

from faker import Faker
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# ==========================================
# 1. Configuration
# ==========================================

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

fake = Faker("en_IN")

# Fixed seeds for reproducibility
random.seed(42)
Faker.seed(42)
fake.seed_instance(42)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)


# ==========================================
# 2. Dataset Configuration
# ==========================================

NUM_CUSTOMERS = 1000
NUM_CATEGORIES = 20
NUM_PRODUCTS = 500
NUM_ORDERS = 5000

CATEGORIES = [
    "Electronics", "Clothing", "Footwear", "Books",
    "Home Appliances", "Furniture", "Beauty",
    "Sports", "Groceries", "Toys", "Accessories",
    "Gaming", "Kitchen", "Stationery", "Jewellery",
    "Automotive", "Health", "Pet Supplies",
    "Travel", "Garden"
]

PRODUCTS = {
    "Electronics": ["Smartphone", "Laptop", "Headphones"],
    "Clothing": ["T-Shirt", "Jeans", "Jacket"],
    "Footwear": ["Running Shoes", "Sandals", "Boots"],
    "Books": ["Novel", "Textbook", "Biography"],
    "Home Appliances": ["Mixer", "Refrigerator", "Microwave"],
    "Furniture": ["Chair", "Table", "Sofa"],
    "Beauty": ["Face Wash", "Moisturizer", "Perfume"],
    "Sports": ["Cricket Bat", "Football", "Yoga Mat"],
    "Groceries": ["Rice", "Oil", "Snacks"],
    "Toys": ["Puzzle", "Action Figure", "Board Game"],
    "Accessories": ["Wallet", "Watch", "Belt"],
    "Gaming": ["Game Controller", "Gaming Mouse", "Keyboard"],
    "Kitchen": ["Cookware", "Water Bottle", "Dinner Set"],
    "Stationery": ["Notebook", "Pen Set", "Marker"],
    "Jewellery": ["Necklace", "Ring", "Bracelet"],
    "Automotive": ["Car Charger", "Seat Cover", "Helmet"],
    "Health": ["Thermometer", "Fitness Band", "Massager"],
    "Pet Supplies": ["Pet Food", "Pet Bed", "Leash"],
    "Travel": ["Backpack", "Suitcase", "Travel Pillow"],
    "Garden": ["Planter", "Garden Tools", "Watering Can"]
}

ORDER_STATUSES = [
    "pending",
    "processing",
    "shipped",
    "delivered",
    "cancelled"
]

PAYMENT_METHODS = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking",
    "Cash on Delivery"
]


# ==========================================
# 3. Generate Customers
# ==========================================

def generate_customers():

    customers = []

    for _ in range(NUM_CUSTOMERS):

        customers.append({
            "name": fake.name(),
            "email": fake.unique.email(),
            "city": fake.city(),
            "created_at": fake.date_time_between(
                start_date=datetime(2022, 1, 1),
                end_date=datetime(2026, 1, 1)
            )
        })

    return customers


# ==========================================
# 4. Generate Categories
# ==========================================

def generate_categories():

    return [
        {"category_name": category}
        for category in CATEGORIES
    ]


# ==========================================
# 5. Generate Products
# ==========================================

def generate_products():

    products = []

    for i in range(NUM_PRODUCTS):

        category = random.choice(CATEGORIES)

        products.append({
            "category_id": CATEGORIES.index(category) + 1,
            "name": random.choice(PRODUCTS[category]),
            "sku": f"SKU-{i + 1:05d}",
            "price": round(random.uniform(100, 50000), 2),
            "created_at": fake.date_time_between(
                start_date=datetime(2022, 1, 1),
                end_date=datetime(2026, 1, 1)
            )
        })

    # Map product IDs to their actual catalog prices
    product_prices = {
        index + 1: product["price"]
        for index, product in enumerate(products)
    }

    return products, product_prices


# ==========================================
# 6. Generate Orders
# ==========================================

def generate_orders():

    orders = []

    for _ in range(NUM_ORDERS):

        orders.append({
            "customer_id": random.randint(
                1, NUM_CUSTOMERS
            ),
            "order_date": fake.date_time_between(
                start_date=datetime(2024, 1, 1),
                end_date=datetime(2026, 12, 1)
            ),
            "status": random.choices(
                ORDER_STATUSES,
                weights=[10, 15, 15, 50, 10]
            )[0]
        })

    return orders


# ==========================================
# 7. Generate Order Items
# ==========================================

def generate_order_items(product_prices):

    items = []
    order_totals = {}

    for order_id in range(1, NUM_ORDERS + 1):

        num_items = random.randint(1, 4)

        order_total = 0

        # Avoid duplicate products within one order
        selected_products = random.sample(
            range(1, NUM_PRODUCTS + 1),
            num_items
        )

        for product_id in selected_products:

            quantity = random.randint(1, 5)

            # Derive price from the product catalog
            base_price = product_prices[product_id]

            unit_price = round(
                base_price * random.uniform(0.90, 1.05),
                2
            )

            items.append({
                "order_id": order_id,
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price
            })

            order_total += quantity * unit_price

        order_totals[order_id] = round(
            order_total, 2
        )

    return items, order_totals


# ==========================================
# 8. Generate Payments
# ==========================================

def generate_payments(order_totals, orders):

    payments = []

    for order_id, order in enumerate(orders, start=1):

        order_status = order["status"]

        if order_status == "delivered":

            payment_status = random.choices(
                ["successful", "refunded", "pending"],
                weights=[85, 10, 5]
            )[0]

        elif order_status == "cancelled":

            payment_status = random.choices(
                ["failed", "refunded", "pending"],
                weights=[60, 30, 10]
            )[0]

        else:

            payment_status = random.choices(
                ["successful", "failed", "pending"],
                weights=[65, 15, 20]
            )[0]

        payments.append({
            "order_id": order_id,
            "amount": order_totals[order_id],
            "payment_method": random.choice(
                PAYMENT_METHODS
            ),
            "payment_status": payment_status,
            "paid_at": (
                order["order_date"]
                if payment_status in ["successful", "refunded"]
                else None
            )
        })

    return payments


# ==========================================
# 9. Insert Data into PostgreSQL
# ==========================================

def insert_data():

    print("Generating e-commerce dataset...")

    customers = generate_customers()
    categories = generate_categories()

    products, product_prices = generate_products()

    orders = generate_orders()

    order_items, order_totals = generate_order_items(
        product_prices
    )

    payments = generate_payments(
        order_totals,
        orders
    )

    print("\nGenerated records:")

    print("Customers:", len(customers))
    print("Categories:", len(categories))
    print("Products:", len(products))
    print("Orders:", len(orders))
    print("Order Items:", len(order_items))
    print("Payments:", len(payments))

    # Transaction: all inserts succeed or all roll back
    with engine.begin() as connection:

        print("\nResetting existing dataset...")

        connection.execute(text("""
            TRUNCATE TABLE
                payments,
                order_items,
                orders,
                products,
                categories,
                customers
            RESTART IDENTITY CASCADE
        """))

        # Insert customers
        connection.execute(
            text("""
                INSERT INTO customers
                (name, email, city, created_at)
                VALUES
                (:name, :email, :city, :created_at)
            """),
            customers
        )

        # Insert categories
        connection.execute(
            text("""
                INSERT INTO categories
                (category_name)
                VALUES
                (:category_name)
            """),
            categories
        )

        # Insert products
        connection.execute(
            text("""
                INSERT INTO products
                (category_id, name, sku, price, created_at)
                VALUES
                (:category_id, :name, :sku, :price, :created_at)
            """),
            products
        )

        # Insert orders
        connection.execute(
            text("""
                INSERT INTO orders
                (customer_id, order_date, status)
                VALUES
                (:customer_id, :order_date, :status)
            """),
            orders
        )

        # Insert order items
        connection.execute(
            text("""
                INSERT INTO order_items
                (order_id, product_id, quantity, unit_price)
                VALUES
                (:order_id, :product_id, :quantity, :unit_price)
            """),
            order_items
        )

        # Insert payments
        connection.execute(
            text("""
                INSERT INTO payments
                (order_id, amount, payment_method,
                 payment_status, paid_at)
                VALUES
                (:order_id, :amount, :payment_method,
                 :payment_status, :paid_at)
            """),
            payments
        )

    print("\nDataset inserted successfully!")

    print("\nDatabase record counts:")

    with engine.connect() as connection:

        tables = [
            "customers",
            "categories",
            "products",
            "orders",
            "order_items",
            "payments"
        ]

        for table in tables:

            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            print(f"{table}: {count}")


# ==========================================
# 10. Main Execution
# ==========================================

if __name__ == "__main__":
    insert_data()
