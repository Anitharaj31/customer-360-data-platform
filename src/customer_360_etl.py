from pathlib import Path
import re
import sqlite3

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
DATABASE_PATH = BASE_DIR / "customer360.db"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def normalize_email(email: str) -> str:
    if pd.isna(email):
        return ""

    return str(email).strip().lower()


def normalize_phone(phone: str) -> str:
    if pd.isna(phone):
        return ""

    return re.sub(r"\D", "", str(phone))


def load_source_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    customers = pd.read_csv(RAW_DIR / "crm_customers.csv")
    orders = pd.read_csv(RAW_DIR / "orders.csv")
    tickets = pd.read_csv(RAW_DIR / "support_tickets.csv")

    return customers, orders, tickets


def clean_customer_data(customers: pd.DataFrame) -> pd.DataFrame:
    cleaned = customers.copy()

    cleaned["normalized_email"] = cleaned["email"].apply(normalize_email)
    cleaned["normalized_phone"] = cleaned["phone"].apply(normalize_phone)
    cleaned["signup_date"] = pd.to_datetime(cleaned["signup_date"])

    cleaned = cleaned.sort_values(
        by=["signup_date", "customer_id"]
    )

    cleaned = cleaned.drop_duplicates(
        subset=["normalized_email"],
        keep="first",
    )

    cleaned = cleaned.drop_duplicates(
        subset=["normalized_phone"],
        keep="first",
    )

    return cleaned


def build_order_summary(orders: pd.DataFrame) -> pd.DataFrame:
    orders = orders.copy()
    orders["order_date"] = pd.to_datetime(orders["order_date"])

    completed_orders = orders[
        orders["order_status"] == "Completed"
    ].copy()

    order_summary = (
        completed_orders.groupby("customer_id")
        .agg(
            total_orders=("order_id", "count"),
            total_spent=("order_amount", "sum"),
            average_order_value=("order_amount", "mean"),
            last_order_date=("order_date", "max"),
        )
        .reset_index()
    )

    order_summary["total_spent"] = order_summary[
        "total_spent"
    ].round(2)

    order_summary["average_order_value"] = order_summary[
        "average_order_value"
    ].round(2)

    return order_summary


def build_support_summary(tickets: pd.DataFrame) -> pd.DataFrame:
    tickets = tickets.copy()
    tickets["ticket_date"] = pd.to_datetime(tickets["ticket_date"])

    support_summary = (
        tickets.groupby("customer_id")
        .agg(
            total_support_tickets=("ticket_id", "count"),
            open_support_tickets=(
                "status",
                lambda values: (values == "Open").sum(),
            ),
            high_priority_tickets=(
                "priority",
                lambda values: (values == "High").sum(),
            ),
            last_ticket_date=("ticket_date", "max"),
        )
        .reset_index()
    )

    return support_summary


def assign_customer_segment(row: pd.Series) -> str:
    total_spent = row["total_spent"]
    total_orders = row["total_orders"]

    if total_spent >= 5000:
        return "VIP"

    if total_spent >= 2500 or total_orders >= 5:
        return "High Value"

    if total_spent >= 1000:
        return "Growth"

    return "Standard"


def build_customer_360(
    customers: pd.DataFrame,
    order_summary: pd.DataFrame,
    support_summary: pd.DataFrame,
) -> pd.DataFrame:
    customer_360 = customers.merge(
        order_summary,
        on="customer_id",
        how="left",
    )

    customer_360 = customer_360.merge(
        support_summary,
        on="customer_id",
        how="left",
    )

    numeric_columns = [
        "total_orders",
        "total_spent",
        "average_order_value",
        "total_support_tickets",
        "open_support_tickets",
        "high_priority_tickets",
    ]

    customer_360[numeric_columns] = (
        customer_360[numeric_columns]
        .fillna(0)
    )

    integer_columns = [
        "total_orders",
        "total_support_tickets",
        "open_support_tickets",
        "high_priority_tickets",
    ]

    customer_360[integer_columns] = (
        customer_360[integer_columns]
        .astype(int)
    )

    customer_360["customer_segment"] = customer_360.apply(
        assign_customer_segment,
        axis=1,
    )

    customer_360["customer_full_name"] = (
        customer_360["first_name"]
        + " "
        + customer_360["last_name"]
    )

    selected_columns = [
        "customer_id",
        "customer_full_name",
        "email",
        "phone",
        "city",
        "state",
        "signup_date",
        "total_orders",
        "total_spent",
        "average_order_value",
        "last_order_date",
        "total_support_tickets",
        "open_support_tickets",
        "high_priority_tickets",
        "last_ticket_date",
        "customer_segment",
    ]

    return customer_360[selected_columns]


def run_data_quality_checks(customer_360: pd.DataFrame) -> None:
    assert customer_360["customer_id"].is_unique
    assert customer_360["email"].notna().all()
    assert (customer_360["total_spent"] >= 0).all()
    assert (customer_360["total_orders"] >= 0).all()

    print("Data quality checks passed.")


def save_outputs(
    customer_360: pd.DataFrame,
    customers: pd.DataFrame,
    orders: pd.DataFrame,
    tickets: pd.DataFrame,
) -> None:
    customer_360.to_csv(
        PROCESSED_DIR / "customer_360.csv",
        index=False,
    )

    with sqlite3.connect(DATABASE_PATH) as connection:
        customers.to_sql(
            "dim_customers",
            connection,
            if_exists="replace",
            index=False,
        )

        orders.to_sql(
            "fact_orders",
            connection,
            if_exists="replace",
            index=False,
        )

        tickets.to_sql(
            "fact_support_tickets",
            connection,
            if_exists="replace",
            index=False,
        )

        customer_360.to_sql(
            "customer_360",
            connection,
            if_exists="replace",
            index=False,
        )


def create_summary_report(customer_360: pd.DataFrame) -> None:
    summary = (
        customer_360.groupby("customer_segment")
        .agg(
            customer_count=("customer_id", "count"),
            total_revenue=("total_spent", "sum"),
            average_customer_value=("total_spent", "mean"),
            total_orders=("total_orders", "sum"),
        )
        .reset_index()
        .sort_values(
            by="total_revenue",
            ascending=False,
        )
    )

    summary["total_revenue"] = summary[
        "total_revenue"
    ].round(2)

    summary["average_customer_value"] = summary[
        "average_customer_value"
    ].round(2)

    summary.to_csv(
        REPORTS_DIR / "customer_segment_summary.csv",
        index=False,
    )


def main() -> None:
    customers, orders, tickets = load_source_data()

    cleaned_customers = clean_customer_data(customers)
    order_summary = build_order_summary(orders)
    support_summary = build_support_summary(tickets)

    customer_360 = build_customer_360(
        cleaned_customers,
        order_summary,
        support_summary,
    )

    run_data_quality_checks(customer_360)

    save_outputs(
        customer_360,
        cleaned_customers,
        orders,
        tickets,
    )

    create_summary_report(customer_360)

    duplicates_removed = len(customers) - len(cleaned_customers)

    print("Customer 360 pipeline completed successfully.")
    print(f"Source customer records: {len(customers)}")
    print(f"Duplicates removed: {duplicates_removed}")
    print(f"Customer 360 records: {len(customer_360)}")
    print(f"Database created: {DATABASE_PATH.name}")


if __name__ == "__main__":
    main()