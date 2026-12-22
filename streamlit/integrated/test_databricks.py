import os
from databricks import sql
from dotenv import load_dotenv

load_dotenv()

with sql.connect(
    server_hostname=os.getenv("DATABRICKS_HOST"),
    http_path=os.getenv("DATABRICKS_HTTP_PATH"),
    access_token=os.getenv("DATABRICKS_TOKEN"),
    catalog=os.getenv("DATABRICKS_CATALOG"),
    schema=os.getenv("DATABRICKS_SCHEMA")
) as conn:

    print("Successfully connected to Databricks!")

    with conn.cursor() as cur:

        cur.execute("""
            SELECT COUNT(*)
            FROM workspace.gym_warehouse.fact_attendance
        """)

        print("Total attendance records:", cur.fetchone()[0])