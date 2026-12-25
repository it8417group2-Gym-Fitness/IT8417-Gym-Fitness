# Databricks notebook source
spark.sql("CREATE SCHEMA IF NOT EXISTS gym_staging")

print("Staging schema created")

# COMMAND ----------

exclude_columns = {
    "downtown_membership_plan": ["freeze_allowed", "cancellation_policy"],
    "downtown_member": ["referral_source", "emergency_contact"],
    "downtown_trainer": ["availability_status", "languages_spoken"],
    "downtown_class_schedule": ["difficulty_level", "required_equipment"],
    "downtown_attendance": ["device_checked_in", "staff_notes"],
    "suburb_client": ["waiver_code", "marketing_opt_in"],
    "suburb_instructor": ["preferred_shift", "availability_status"],
    "suburb_session": ["session_type", "target_muscle"],
    "suburb_checkin": ["staff_notes", "locker_number"]
}

for table, columns in exclude_columns.items():
    df = spark.table(f"gym_bronze.{table}")

    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(f"{table}: Missing columns {missing}")

    cleaned_df = df.drop(*columns)

    cleaned_df.write.format("delta").mode("overwrite").saveAsTable(
        f"gym_staging.{table}"
    )

    print(f"{table}: {len(df.columns)} -> {len(cleaned_df.columns)} columns")

# COMMAND ----------

from pyspark.sql import functions as F

for table in exclude_columns:
    df = spark.table(f"gym_staging.{table}")

    print(f"\nTable: {table}")

    missing_values = df.select([
        F.count(F.when(F.col(c).isNull(), 1)).alias(c)
        for c in df.columns
    ])

    display(missing_values)

# COMMAND ----------

missing_summary = []

for table in exclude_columns:
    df = spark.table(f"gym_staging.{table}")

    counts = df.select([
        F.count(F.when(F.col(c).isNull(), 1)).alias(c)
        for c in df.columns
    ]).first()

    for column in df.columns:
        if counts[column] > 0:
            missing_summary.append(
                (table, column, counts[column])
            )

display(spark.createDataFrame(
    missing_summary,
    "table_name STRING, column_name STRING, missing_count LONG"
))

# COMMAND ----------

spark.sql("""
UPDATE gym_staging.downtown_class_schedule
SET location = 'Unknown'
WHERE location IS NULL
""")

spark.sql("""
UPDATE gym_staging.suburb_checkin
SET checkin_status = 'Unknown'
WHERE checkin_status IS NULL
""")

print("Missing values handled successfully")

# COMMAND ----------

from pyspark.sql.functions import col, lower, trim, regexp_replace

columns_to_clean = {
    "downtown_member": ["email", "name"],
    "downtown_trainer": ["specialization"],
    "downtown_membership_plan": ["plan_name"],
    "downtown_class_schedule": ["class_name", "location"],
    "suburb_client": ["contact_email", "client_name", "current_plan"],
    "suburb_instructor": ["specialization"],
    "suburb_session": ["session_name"],
    "suburb_checkin": ["session_name"]
}

for table, columns in columns_to_clean.items():
    df = spark.table(f"gym_staging.{table}")

    for c in columns:
        df = df.withColumn(c, lower(trim(col(c))))

        if c in ["plan_name", "current_plan"]:
            df = df.withColumn(c, regexp_replace(col(c), "-", " "))

    df.write.format("delta").mode("overwrite").saveAsTable(
        f"gym_staging.{table}"
    )

    print(f"{table}: cleaned")

# COMMAND ----------

duplicate_summary = []

for table in exclude_columns:
    df = spark.table(f"gym_staging.{table}")

    before = df.count()
    unique = df.dropDuplicates().count()

    duplicate_summary.append(
        (table, before, unique, before - unique)
    )

display(spark.createDataFrame(
    duplicate_summary,
    ["table_name", "total_records", "unique_records", "duplicates"]
))

# COMMAND ----------

display(spark.sql("""
SELECT email, COUNT(*) AS duplicate_count,
       COLLECT_LIST(member_id) AS member_ids
FROM gym_staging.downtown_member
WHERE email IS NOT NULL
GROUP BY email
HAVING COUNT(*) > 1
"""))

display(spark.sql("""
SELECT contact_email, COUNT(*) AS duplicate_count,
       COLLECT_LIST(client_id) AS client_ids
FROM gym_staging.suburb_client
WHERE contact_email IS NOT NULL
GROUP BY contact_email
HAVING COUNT(*) > 1
"""))

# COMMAND ----------

display(spark.sql("""
SELECT *
FROM gym_staging.downtown_member
WHERE member_id IN (2, 27)
"""))

display(spark.sql("""
SELECT *
FROM gym_staging.suburb_client
WHERE client_id IN (4, 26)
"""))

# COMMAND ----------


# Dynamic customer and attendance duplicate removal

def dedupe_branch(person_tbl, pk, email_col,
                  act_tbl, act_pk, act_fk, event_cols):

    p_before = spark.table(person_tbl).count()
    a_before = spark.table(act_tbl).count()

    # Identify duplicate customers by normalized email
    spark.sql(f"""
        CREATE OR REPLACE TEMP VIEW customer_id_map AS
        SELECT {pk} AS old_id,
               MIN({pk}) OVER (
                   PARTITION BY LOWER(TRIM({email_col}))
               ) AS new_id
        FROM {person_tbl}
        WHERE {email_col} IS NOT NULL
          AND TRIM({email_col}) <> ''
    """)

    # Update attendance records before removing customers
    spark.sql(f"""
        MERGE INTO {act_tbl} AS a
        USING customer_id_map AS m
        ON a.{act_fk} = m.old_id
        WHEN MATCHED AND m.old_id <> m.new_id
        THEN UPDATE SET a.{act_fk} = m.new_id
    """)

    # Remove duplicate customers
    spark.sql(f"""
        MERGE INTO {person_tbl} AS p
        USING customer_id_map AS m
        ON p.{pk} = m.old_id
        WHEN MATCHED AND m.old_id <> m.new_id
        THEN DELETE
    """)

    # Identify duplicate attendance events
    partition_cols = ", ".join([act_fk] + event_cols)

    spark.sql(f"""
        CREATE OR REPLACE TEMP VIEW duplicate_events AS
        SELECT {act_pk}
        FROM (
            SELECT {act_pk},
                   ROW_NUMBER() OVER (
                       PARTITION BY {partition_cols}
                       ORDER BY {act_pk}
                   ) AS rn
            FROM {act_tbl}
        )
        WHERE rn > 1
    """)

    # Remove duplicate events
    spark.sql(f"""
        MERGE INTO {act_tbl} AS a
        USING duplicate_events AS d
        ON a.{act_pk} = d.{act_pk}
        WHEN MATCHED THEN DELETE
    """)

    spark.catalog.dropTempView("customer_id_map")
    spark.catalog.dropTempView("duplicate_events")

    p_after = spark.table(person_tbl).count()
    a_after = spark.table(act_tbl).count()

    print(f"{person_tbl}: {p_before} -> {p_after}")
    print(f"{act_tbl}: {a_before} -> {a_after}")


# Downtown gym
dedupe_branch(
    "gym_staging.downtown_member",
    "member_id",
    "email",
    "gym_staging.downtown_attendance",
    "attendance_id",
    "member_id",
    ["class_id", "attended_at"]
)

# Suburb gym
dedupe_branch(
    "gym_staging.suburb_client",
    "client_id",
    "contact_email",
    "gym_staging.suburb_checkin",
    "checkin_id",
    "client_id",
    ["LOWER(TRIM(session_name))", "checkin_date_time"]
)

print("Dynamic duplicate removal completed")


# COMMAND ----------


from pyspark.sql.functions import current_timestamp, lit, col

spark.sql("CREATE SCHEMA IF NOT EXISTS gym_warehouse")

spark.sql("""
CREATE TABLE IF NOT EXISTS gym_warehouse.etl_log (
    run_ts TIMESTAMP,
    step STRING,
    table_name STRING,
    rows_before BIGINT,
    rows_after BIGINT,
    note STRING
) USING DELTA
""")

tables = [
    "downtown_membership_plan",
    "downtown_member",
    "downtown_trainer",
    "downtown_class_schedule",
    "downtown_attendance",
    "suburb_client",
    "suburb_instructor",
    "suburb_session",
    "suburb_checkin"
]

comparison = []

for table in tables:
    before = spark.table(f"gym_bronze.{table}").count()
    after = spark.table(f"gym_staging.{table}").count()

    comparison.append(
        (table, before, after, before - after)
    )

comparison_df = spark.createDataFrame(
    comparison,
    ["table_name", "before_cleaning",
     "after_cleaning", "records_removed"]
)

display(comparison_df)

log_df = comparison_df.select(
    current_timestamp().alias("run_ts"),
    lit("staging cleaning").alias("step"),
    col("table_name"),
    col("before_cleaning").alias("rows_before"),
    col("after_cleaning").alias("rows_after"),
    lit("Staging cleaning completed").alias("note")
)

log_df.write.format("delta").mode("append").saveAsTable(
    "gym_warehouse.etl_log"
)

print("ETL log saved successfully")


# COMMAND ----------

display(spark.sql("""
SELECT 'Downtown' AS branch,
       COUNT(*) AS orphan_records
FROM gym_staging.downtown_attendance a
LEFT JOIN gym_staging.downtown_member m
ON a.member_id = m.member_id
WHERE m.member_id IS NULL

UNION ALL

SELECT 'Suburb' AS branch,
       COUNT(*) AS orphan_records
FROM gym_staging.suburb_checkin c
LEFT JOIN gym_staging.suburb_client s
ON c.client_id = s.client_id
WHERE s.client_id IS NULL
"""))
