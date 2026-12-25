# Databricks notebook source
spark.sql("CREATE SCHEMA IF NOT EXISTS gym_warehouse")

print("Warehouse schema created successfully")

# COMMAND ----------


spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.dim_customer AS

WITH customers AS (
    SELECT *,
        COALESCE(
            NULLIF(LOWER(TRIM(email)), ''),
            CONCAT(branch, '_', customer_id)
        ) AS person_identity
    FROM gym_staging.unified_customers
),
ranked AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY person_identity
            ORDER BY registration_date NULLS LAST,
                     branch, customer_id
        ) AS rn,
        SIZE(COLLECT_SET(branch) OVER (
            PARTITION BY person_identity
        )) AS branch_count
    FROM customers
)

SELECT
    CONCAT(branch, '_', customer_id) AS customer_key,
    customer_id,
    INITCAP(customer_name) AS customer_name,
    registration_date,
    CASE
        WHEN branch_count > 1 THEN 'Both'
        ELSE branch
    END AS branch,
    email
FROM ranked
WHERE rn = 1
""")

display(spark.table("gym_warehouse.dim_customer"))

print("Total unique customers:",
      spark.table("gym_warehouse.dim_customer").count())


# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.dim_trainer AS
SELECT
    CONCAT(branch, '_', trainer_id) AS trainer_key,
    trainer_id,
    trainer_name,
    specialization,
    branch
FROM gym_staging.unified_trainers
""")

display(spark.table("gym_warehouse.dim_trainer"))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.dim_class AS
SELECT
    CONCAT(branch, '_', class_id) AS class_key,
    class_id,
    class_name,
    schedule_time,
    location,
    capacity,
    branch
FROM gym_staging.unified_classes
""")

display(spark.table("gym_warehouse.dim_class"))

# COMMAND ----------


spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.dim_plan AS
SELECT
    CONCAT(p.branch, '_', p.plan_name) AS plan_key,
    p.plan_name,
    COALESCE(p.monthly_fee, d.monthly_fee) AS monthly_fee,
    COALESCE(p.duration_months, d.duration_months) AS duration_months,
    p.branch
FROM gym_staging.unified_plans p
LEFT JOIN gym_staging.unified_plans d
    ON LOWER(TRIM(p.plan_name)) =
       LOWER(TRIM(d.plan_name))
    AND d.branch = 'Downtown'
    AND p.branch = 'Suburb'
""")

display(spark.table("gym_warehouse.dim_plan"))

print("Total plans:",
      spark.table("gym_warehouse.dim_plan").count())

print("Plans with missing fees:",
      spark.table("gym_warehouse.dim_plan")
      .filter("monthly_fee IS NULL").count())

print("Plans with missing duration:",
      spark.table("gym_warehouse.dim_plan")
      .filter("duration_months IS NULL").count())


# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.dim_date AS
SELECT
    CAST(DATE_FORMAT(full_date, 'yyyyMMdd') AS INT) AS date_key,
    full_date,
    YEAR(full_date) AS year,
    MONTH(full_date) AS month,
    DAY(full_date) AS day,
    DATE_FORMAT(full_date, 'EEEE') AS day_name,
    QUARTER(full_date) AS quarter
FROM (
    SELECT EXPLODE(SEQUENCE(
        MIN(TO_DATE(attendance_time)),
        MAX(TO_DATE(attendance_time)),
        INTERVAL 1 DAY
    )) AS full_date
    FROM gym_staging.unified_attendance
)
""")

display(spark.table("gym_warehouse.dim_date"))

# COMMAND ----------


spark.sql("""
CREATE OR REPLACE TABLE gym_warehouse.fact_attendance AS
SELECT
    CONCAT(a.branch, '_', a.attendance_id) AS attendance_key,
    dc.customer_key AS customer_key,
    CONCAT(a.branch, '_', a.class_id) AS class_key,
    CONCAT(a.branch, '_', c.trainer_id) AS trainer_key,
    CONCAT(a.branch, '_', p.plan_name) AS plan_key,
    CAST(DATE_FORMAT(a.attendance_time, 'yyyyMMdd') AS INT) AS date_key,
    a.attendance_status,
    a.branch,
    1 AS attendance_count,
    CASE
        WHEN a.attendance_status = 'present' THEN 1
        ELSE 0
    END AS present_count,
    CASE
        WHEN a.attendance_status IN ('present', 'late') THEN 1
        ELSE 0
    END AS attended_count
FROM gym_staging.unified_attendance a
LEFT JOIN gym_staging.unified_customers u
    ON a.customer_id = u.customer_id
    AND a.branch = u.branch
LEFT JOIN gym_warehouse.dim_customer dc
    ON (
        u.email IS NOT NULL
        AND LOWER(TRIM(u.email)) = LOWER(TRIM(dc.email))
    )
    OR (
        u.email IS NULL
        AND dc.customer_key = CONCAT(a.branch, '_', a.customer_id)
    )
LEFT JOIN gym_staging.unified_classes c
    ON a.class_id = c.class_id
    AND a.branch = c.branch
LEFT JOIN gym_staging.customer_plans p
    ON a.customer_id = p.customer_id
    AND a.branch = p.branch
""")

display(spark.table("gym_warehouse.fact_attendance"))

print("Total fact rows:",
      spark.table("gym_warehouse.fact_attendance").count())

print("Missing customer keys:",
      spark.table("gym_warehouse.fact_attendance")
      .filter("customer_key IS NULL").count())


# COMMAND ----------

tables = [
    "dim_customer",
    "dim_trainer",
    "dim_class",
    "dim_plan",
    "dim_date",
    "fact_attendance"
]

summary = []

for table in tables:
    count = spark.table(f"gym_warehouse.{table}").count()
    summary.append((table, count))

display(spark.createDataFrame(
    summary,
    ["table_name", "total_records"]
))

# COMMAND ----------

checks = []

for table, key in [
    ("dim_customer", "customer_key"),
    ("dim_trainer", "trainer_key"),
    ("dim_class", "class_key"),
    ("dim_plan", "plan_key"),
    ("dim_date", "date_key"),
    ("fact_attendance", "attendance_key")
]:
    df = spark.table(f"gym_warehouse.{table}")
    duplicates = df.count() - df.select(key).distinct().count()
    nulls = df.filter(f"{key} IS NULL").count()
    checks.append((table, duplicates, nulls))

display(spark.createDataFrame(
    checks,
    ["table_name", "duplicate_keys", "null_keys"]
))

# COMMAND ----------

fact = spark.table("gym_warehouse.fact_attendance")

checks = []

for table, key in [
    ("dim_customer", "customer_key"),
    ("dim_trainer", "trainer_key"),
    ("dim_class", "class_key"),
    ("dim_plan", "plan_key"),
    ("dim_date", "date_key")
]:
    dim = spark.table(f"gym_warehouse.{table}")

    missing = fact.join(dim, key, "left_anti").count()

    checks.append((table, missing))

display(spark.createDataFrame(
    checks,
    ["dimension_table", "missing_relationships"]
))

# COMMAND ----------


from pyspark.sql.functions import current_timestamp, lit, col

warehouse_tables = [
    "dim_customer",
    "dim_trainer",
    "dim_class",
    "dim_plan",
    "dim_date",
    "fact_attendance"
]

records = []

for table in warehouse_tables:
    full_name = f"gym_warehouse.{table}"
    count = spark.table(full_name).count()
    records.append((full_name, count))

warehouse_log = spark.createDataFrame(
    records, ["table_name", "total_rows"]
)

log_df = warehouse_log.select(
    current_timestamp().alias("run_ts"),
    lit("warehouse").alias("step"),
    col("table_name"),
    lit(None).cast("long").alias("rows_before"),
    col("total_rows").alias("rows_after"),
    lit("Warehouse loaded successfully").alias("note")
)

log_df.write.format("delta").mode("append").saveAsTable(
    "gym_warehouse.etl_log"
)

display(warehouse_log)

print("Warehouse ETL log saved successfully")


# COMMAND ----------

for table in spark.catalog.listTables("gym_warehouse"):
    print(table.name)
    spark.table(f"gym_warehouse.{table.name}").printSchema()
