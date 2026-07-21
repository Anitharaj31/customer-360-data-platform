from pathlib import Path
import random

import pandas as pd
from faker import Faker


fake = Faker()
random.seed(42)
Faker.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_crm_data(number_of_customers: int = 100) -> pd.DataFrame:
    customers = []

    for customer_id in range(1, number_of_customers + 1):
        customers.append(
            {
                "customer_id": f"C{customer_id:04d}",
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": fake.unique.email(),
                "phone": fake.phone_number(),
                "city": fake.city(),
                "state": fake.state_abbr(),
                "signup_date": fake.date_between(
                    start_date="-3y",
                    end_date="today",
                ),
            }
        )

    return pd.DataFrame(customers)


def generate_orders_data(
    customers: pd.DataFrame,
    number_of_orders: int = 500,
) -> pd.DataFrame:
    orders = []

    for order_id in range(1, number_of_orders + 1):
        customer = customers.sample(1).iloc[0]
        order_amount = round(random.uniform(20, 1500), 2)

        orders.append(
            {
                "order_id": f"O{order_id:05d}",
                "customer_id": customer["customer_id"],
                "order_date": fake.date_between(
                    start_date=customer["signup_date"],
                    end_date="today",
                ),
                "order_amount": order_amount,
                "order_status": random.choice(
                    ["Completed", "Completed", "Completed", "Returned"]
                ),
                "product_category": random.choice(
                    [
                        "Electronics",
                        "Home",
                        "Clothing",
                        "Sports",
                        "Beauty",
                    ]
                ),
            }
        )

    return pd.DataFrame(orders)


def generate_support_data(
    customers: pd.DataFrame,
    number_of_tickets: int = 180,
) -> pd.DataFrame:
    tickets = []

    for ticket_id in range(1, number_of_tickets + 1):
        customer = customers.sample(1).iloc[0]

        tickets.append(
            {
                "ticket_id": f"T{ticket_id:05d}",
                "customer_id": customer["customer_id"],
                "ticket_date": fake.date_between(
                    start_date=customer["signup_date"],
                    end_date="today",
                ),
                "ticket_type": random.choice(
                    [
                        "Delivery",
                        "Refund",
                        "Payment",
                        "Product Issue",
                        "Account",
                    ]
                ),
                "priority": random.choice(["Low", "Medium", "High"]),
                "status": random.choice(["Closed", "Closed", "Open"]),
            }
        )

    return pd.DataFrame(tickets)


def add_duplicate_customer_records(customers: pd.DataFrame) -> pd.DataFrame:
    duplicates = customers.sample(8, random_state=42).copy()

    duplicates["customer_id"] = [
        f"DUP{i:04d}" for i in range(1, len(duplicates) + 1)
    ]

    duplicates.loc[duplicates.index[:4], "email"] = (
        duplicates.loc[duplicates.index[:4], "email"]
        .str.upper()
        .str.strip()
    )

    duplicates.loc[duplicates.index[4:], "phone"] = (
        duplicates.loc[duplicates.index[4:], "phone"]
        .astype(str)
        .str.replace(r"\D", "", regex=True)
    )

    return pd.concat([customers, duplicates], ignore_index=True)


def main() -> None:
    crm_customers = generate_crm_data()
    crm_customers_with_duplicates = add_duplicate_customer_records(crm_customers)

    orders = generate_orders_data(crm_customers)
    support = generate_support_data(crm_customers)

    crm_customers_with_duplicates.to_csv(
        RAW_DIR / "crm_customers.csv",
        index=False,
    )

    orders.to_csv(
        RAW_DIR / "orders.csv",
        index=False,
    )

    support.to_csv(
        RAW_DIR / "support_tickets.csv",
        index=False,
    )

    print("Sample data generated successfully.")
    print(f"CRM records: {len(crm_customers_with_duplicates)}")
    print(f"Orders: {len(orders)}")
    print(f"Support tickets: {len(support)}")


if __name__ == "__main__":
    main()