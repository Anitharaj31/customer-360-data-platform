# Customer 360 Data Platform

## Project Overview

This project builds a Customer 360 data platform by integrating customer, order, and support-ticket data into a unified analytical dataset.

The pipeline demonstrates multi-source ingestion, data cleansing, customer deduplication, transformation, data-quality validation, dimensional modeling, customer segmentation, SQLite warehousing, and SQL analytics.

## Architecture

```text
CRM Customer Data
Orders Data
Support Ticket Data
        |
        v
Python ETL Pipeline
        |
        v
Cleaning and Deduplication
        |
        v
Customer-Level Aggregations
        |
        v
Customer 360 Dataset
        |
        v
SQLite Data Warehouse
        |
        v
SQL Analytics and Reports
```

## Technologies Used
Python
Pandas
Faker
SQLite
SQL
Git
GitHub

## Data Sources
CRM Customers

Contains customer identity and profile data, including:

Customer ID
Name
Email
Phone
City and state
Signup date

## Orders

Contains transaction-level order data, including:

Order ID
Customer ID
Order amount
Order status
Product category
Order date

## Support Tickets

Contains customer-support interaction data, including:

Ticket ID
Customer ID
Ticket type
Priority
Status
Ticket date

## Data Engineering Features

Multi-source CSV ingestion
Email and phone normalization
Duplicate-customer removal
Completed-order filtering
Customer-level order aggregation
Support-ticket aggregation
Customer segmentation
Automated data-quality checks
SQLite warehouse loading
SQL-based business analytics

## Customer Segments

Customers are assigned to one of the following segments:

VIP
High Value
Growth
Standard

Segmentation is based on total spending and number of completed orders.

## Data Quality Checks

The pipeline verifies that:

Customer IDs are unique
Customer email addresses are present
Total spending is non-negative
Total order counts are non-negative

## Project Structure
customer-360-data-platform/
├── data/
│   ├── raw/
│   │   ├── crm_customers.csv
│   │   ├── orders.csv
│   │   └── support_tickets.csv
│   └── processed/
│       └── customer_360.csv
├── reports/
│   └── customer_segment_summary.csv
├── sql/
│   └── analytics.sql
├── src/
│   ├── generate_data.py
│   └── customer_360_etl.py
├── .gitignore
├── README.md
└── requirements.txt

## How to Run
Create and activate a virtual environment:
python3 -m venv venv
source venv/bin/activate
Install dependencies:

pip install -r requirements.txt

Generate sample source data:

python src/generate_data.py

Run the Customer 360 ETL pipeline:

python src/customer_360_etl.py

Run the analytics queries:

sqlite3 customer360.db < sql/analytics.sql

## Pipeline Output

The pipeline produces:

108 source CRM records
8 duplicate records removed
100 unified Customer 360 records
500 order records
180 support-ticket records
Customer segmentation report
SQLite analytical warehouse

## Business Value

The unified Customer 360 dataset can support:

Customer segmentation
Revenue analysis
Customer-service prioritization
Marketing targeting
Retention analysis
High-value customer identification

## Future Enhancements
Replace CSV ingestion with Kafka or APIs
Store raw files in AWS S3
Use Apache Spark for distributed processing
Orchestrate pipelines with Apache Airflow
Load curated data into Snowflake
Implement transformations with dbt
Add Tableau or Power BI dashboards
Add CI/CD and automated testing


