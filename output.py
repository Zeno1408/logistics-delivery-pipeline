

import duckdb 

# Connect to the DuckDB file created by build.py
con = duckdb.connect("logistics.duckdb")

# Show all tables
print("All tables in the database:")
tables = con.execute("SHOW TABLES").fetchall()
for t in tables:
    print(t[0])

# Preview fact table
print("Preview 10 rows of fact_shipments:")
fact_df = con.execute("""
SELECT shipment_id, ship_date, delivery_date, carrier, region, warehouse_id, delivery_days, delayed_flag
FROM fact_shipments
LIMIT 10
""").fetchdf()

print(fact_df)

# Preview Monthly Delay Report 
print("Monthly Delay Report (Top 20 rows by delay rate):")
report_df = con.execute("""
SELECT month, carrier, region, warehouse_id, total_shipments, delayed_shipments, avg_delivery_days, delay_rate
FROM monthly_delay_report
ORDER BY delay_rate DESC
LIMIT 20
""").fetchdf()

print(report_df)

# Summary Stats
summary_df = con.execute("""
SELECT
    COUNT(*) AS total_shipments,
    SUM(delayed_flag) AS total_delayed,
    AVG(delivery_days) AS avg_delivery_days,
    SUM(delayed_flag)*1.0/COUNT(*) AS overall_delay_rate
FROM fact_shipments
""").fetchdf()

print("Summary statistics:")
print(summary_df)

# Delay by Carrier
carrier_df = con.execute("""
SELECT carrier,
       COUNT(*) AS total_shipments,
       SUM(delayed_flag) AS delayed_shipments,
       SUM(delayed_flag)*1.0/COUNT(*) AS delay_rate
FROM fact_shipments
GROUP BY carrier
ORDER BY delay_rate DESC
""").fetchdf()

print("Delay rates by carrier:")
print(carrier_df)

# Bar Chart: Average Delay Rate by Carrier
import matplotlib.pyplot as plt

# Bar chart of delay rates by carrier
carrier_df.plot(kind='bar', x='carrier', y='delay_rate', title='Average Delay Rate by Carrier', legend=False)
plt.ylabel("Delay Rate")
plt.show()

row_col = con.execute("""
SELECT COUNT(*) AS total_rows, COUNT(*) FILTER(WHERE column_name IS NOT NULL) AS total_columns
FROM raw_shipments
""").fetchall()

row_col = con.execute("""
SELECT COUNT(*) AS total_rows, COUNT(*) FILTER(WHERE column_name IS NOT NULL) AS total_columns
FROM raw_shipments
""").fetchall()