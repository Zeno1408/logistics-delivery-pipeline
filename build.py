

import duckdb
from pathlib import Path

DATA_DIR = "data/raw"

con = duckdb.connect("logistics.duckdb")

# --------------------------
# Load Raw Tables
# --------------------------

def load_raw():

    con.execute(f"""
    CREATE OR REPLACE TABLE raw_shipments AS
    SELECT *
    FROM read_csv_auto('{DATA_DIR}/shipments.csv');
    """)

    con.execute(f"""
    CREATE OR REPLACE TABLE raw_tracking AS
    SELECT *
    FROM read_csv_auto('{DATA_DIR}/tracking_events.csv');
    """)

    con.execute(f"""
    CREATE OR REPLACE TABLE raw_warehouses AS
    SELECT *
    FROM read_csv_auto('{DATA_DIR}/warehouses.csv');
    """)

    con.execute(f"""
    CREATE OR REPLACE TABLE raw_carriers AS
    SELECT *
    FROM read_csv_auto('{DATA_DIR}/carriers.csv');
    """)

# --------------------------
# L4 Data Profiling
# --------------------------

def profile_data():

    print("Duplicate shipments")

    print(con.execute("""
    SELECT shipment_id, COUNT(*)
    FROM raw_shipments
    GROUP BY shipment_id
    HAVING COUNT(*) > 1
    """).fetchall())

# --------------------------
# Curated Layer
# --------------------------

def build_curated():

    con.execute("""
    CREATE OR REPLACE TABLE curated_shipments AS
    SELECT
        shipment_id,
        order_id,
        customer_id,
        ship_date,
        delivery_date,
        warehouse_id,
        carrier,
        region
    FROM raw_shipments
    WHERE ship_date IS NOT NULL
    """)

    con.execute("""
    CREATE OR REPLACE TABLE curated_tracking AS
    SELECT
        shipment_id,
        event_time,
        event_type,
        facility_id
    FROM raw_tracking
    """)

# --------------------------
# Fact Table
# --------------------------

def build_fact():

    con.execute("""
    CREATE OR REPLACE TABLE fact_shipments AS
    SELECT
        s.shipment_id,
        s.ship_date,
        s.delivery_date,
        s.carrier,
        s.region,
        s.warehouse_id,

        DATE_DIFF('day', s.ship_date, s.delivery_date) AS delivery_days,

        CASE
            WHEN DATE_DIFF('day', s.ship_date, s.delivery_date) > 5
            THEN 1
            ELSE 0
        END AS delayed_flag

    FROM curated_shipments s
    """)

# --------------------------
# Monthly Delay Report
# --------------------------

def build_delay_report():

    con.execute("""
    CREATE OR REPLACE TABLE monthly_delay_report AS
    SELECT
        DATE_TRUNC('month', ship_date) AS month,
        carrier,
        region,
        warehouse_id,

        COUNT(*) AS total_shipments,
        SUM(delayed_flag) AS delayed_shipments,
        AVG(delivery_days) AS avg_delivery_days,

        SUM(delayed_flag) * 1.0 / COUNT(*) AS delay_rate

    FROM fact_shipments
    GROUP BY 1,2,3,4
    """)

# --------------------------
# Query Plan Inspection
# --------------------------

def inspect_queries():

    print(con.execute("""
    EXPLAIN
    SELECT *
    FROM fact_shipments
    WHERE region='West'
    """).fetchall())

# --------------------------
# Main Pipeline
# --------------------------

def main():

    print("Loading raw data")
    load_raw()

    print("Profiling data")
    profile_data()

    print("Building curated layer")
    build_curated()

    print("Building fact table")
    build_fact()

    print("Generating delay report")
    build_delay_report()

    print("Inspecting query plan")
    inspect_queries()

    print("Pipeline complete")

if __name__ == "__main__":
    main()