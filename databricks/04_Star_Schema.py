# Databricks notebook source
tables = spark.sql("SHOW TABLES IN gym_staging").collect()

for table in tables:
    print(f"\nTable: {table.tableName}")
    spark.table(f"gym_staging.{table.tableName}").printSchema()

# COMMAND ----------

for table in tables:
    df = spark.table(f"gym_staging.{table.tableName}")
    print(f"{table.tableName}:")
    print(df.columns)
    print()

# COMMAND ----------

display(spark.sql("""
CREATE OR REPLACE TABLE gym_staging.unified_customers AS

SELECT
    member_id AS customer_id,
    name AS customer_name,
    email,
    join_date AS registration_date,
    phone,
    'Downtown' AS branch
FROM gym_staging.downtown_member

UNION ALL

SELECT
    client_id AS customer_id,
    client_name AS customer_name,
    contact_email AS email,
    signup_date AS registration_date,
    mobile_number AS phone,
    'Suburb' AS branch
FROM gym_staging.suburb_client
"""))

display(spark.table("gym_staging.unified_customers"))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.unified_trainers AS

SELECT
    trainer_id,
    trainer_name,
    specialization,
    'Downtown' AS branch
FROM gym_staging.downtown_trainer

UNION ALL

SELECT
    inst_id AS trainer_id,
    instructor_name AS trainer_name,
    specialization,
    'Suburb' AS branch
FROM gym_staging.suburb_instructor
""")

display(spark.table("gym_staging.unified_trainers"))

# COMMAND ----------

display(spark.sql("""
SELECT *
FROM gym_staging.downtown_membership_plan
"""))

display(spark.sql("""
SELECT DISTINCT current_plan
FROM gym_staging.suburb_client
ORDER BY current_plan
"""))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.unified_plans AS

SELECT
    plan_name,
    monthly_fee,
    duration_months,
    'Downtown' AS branch
FROM gym_staging.downtown_membership_plan

UNION ALL

SELECT DISTINCT
    current_plan AS plan_name,
    NULL AS monthly_fee,
    NULL AS duration_months,
    'Suburb' AS branch
FROM gym_staging.suburb_client
WHERE current_plan IS NOT NULL
""")

display(spark.table("gym_staging.unified_plans"))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.customer_plans AS

SELECT
    m.member_id AS customer_id,
    p.plan_name,
    'Downtown' AS branch
FROM gym_staging.downtown_member m
LEFT JOIN gym_staging.downtown_membership_plan p
ON m.plan_id = p.plan_id

UNION ALL

SELECT
    client_id AS customer_id,
    current_plan AS plan_name,
    'Suburb' AS branch
FROM gym_staging.suburb_client
""")

display(spark.table("gym_staging.customer_plans"))

# COMMAND ----------

display(spark.sql("""
SELECT
    c.customer_id,
    c.plan_name,
    c.branch
FROM gym_staging.customer_plans c
LEFT JOIN gym_staging.unified_plans p
ON c.plan_name = p.plan_name
AND c.branch = p.branch
WHERE p.plan_name IS NULL
"""))

# COMMAND ----------

print("Downtown Classes:")
spark.table("gym_staging.downtown_class_schedule").printSchema()

print("Suburb Sessions:")
spark.table("gym_staging.suburb_session").printSchema()

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.unified_classes AS

SELECT
    class_id,
    LOWER(TRIM(class_name)) AS class_name,
    schedule_time,
    location,
    capacity,
    trainer_id,
    'Downtown' AS branch
FROM gym_staging.downtown_class_schedule

UNION ALL

SELECT
    session_code AS class_id,
    LOWER(TRIM(session_name)) AS class_name,
    CAST(CONCAT(
        CAST(session_date AS STRING), ' ',
        DATE_FORMAT(session_time, 'HH:mm:ss')
    ) AS TIMESTAMP) AS schedule_time,
    CAST(room_number AS STRING) AS location,
    max_spots AS capacity,
    inst_id AS trainer_id,
    'Suburb' AS branch
FROM gym_staging.suburb_session
""")

display(spark.table("gym_staging.unified_classes"))

# COMMAND ----------

display(spark.sql("""
SELECT
    c.checkin_id,
    c.session_name,
    c.checkin_date_time,
    COUNT(s.class_id) AS matching_classes
FROM gym_staging.suburb_checkin c
LEFT JOIN gym_staging.unified_classes s
ON LOWER(TRIM(c.session_name)) = s.class_name
AND TO_DATE(c.checkin_date_time) = TO_DATE(s.schedule_time)
AND s.branch = 'Suburb'
GROUP BY c.checkin_id, c.session_name, c.checkin_date_time
ORDER BY c.checkin_id
"""))

# COMMAND ----------

display(spark.sql("""
SELECT
    c.checkin_id,
    c.session_name,
    COUNT(s.class_id) AS matching_classes
FROM gym_staging.suburb_checkin c
LEFT JOIN gym_staging.unified_classes s
ON LOWER(TRIM(c.session_name)) = s.class_name
AND TO_DATE(c.checkin_date_time) = TO_DATE(s.schedule_time)
AND s.branch = 'Suburb'
GROUP BY c.checkin_id, c.session_name
HAVING COUNT(s.class_id) != 1
"""))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.rejected_checkins AS

SELECT
    c.*,
    'No matching scheduled class' AS rejection_reason
FROM gym_staging.suburb_checkin c
LEFT JOIN gym_staging.unified_classes s
ON LOWER(TRIM(c.session_name)) = s.class_name
AND TO_DATE(c.checkin_date_time) = TO_DATE(s.schedule_time)
AND s.branch = 'Suburb'
WHERE s.class_id IS NULL
""")

display(spark.table("gym_staging.rejected_checkins"))

# COMMAND ----------

display(spark.sql("""
SELECT
    a.attendance_id,
    a.class_id,
    COUNT(c.class_id) AS matching_classes
FROM gym_staging.downtown_attendance a
LEFT JOIN gym_staging.unified_classes c
ON a.class_id = c.class_id
AND c.branch = 'Downtown'
GROUP BY a.attendance_id, a.class_id
HAVING COUNT(c.class_id) != 1
"""))

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gym_staging.unified_attendance AS

SELECT
    attendance_id,
    member_id AS customer_id,
    class_id,
    attended_at AS attendance_time,
    LOWER(TRIM(attendance_status)) AS attendance_status,
    'Downtown' AS branch
FROM gym_staging.downtown_attendance

UNION ALL

SELECT
    c.checkin_id AS attendance_id,
    c.client_id AS customer_id,
    s.class_id,
    c.checkin_date_time AS attendance_time,
    CASE
        WHEN LOWER(TRIM(c.checkin_status)) = 'checked_in'
            THEN 'present'
        WHEN LOWER(TRIM(c.checkin_status)) = 'no_show'
            THEN 'absent'
        ELSE LOWER(TRIM(c.checkin_status))
    END AS attendance_status,
    'Suburb' AS branch
FROM gym_staging.suburb_checkin c
INNER JOIN gym_staging.unified_classes s
ON LOWER(TRIM(c.session_name)) = s.class_name
AND TO_DATE(c.checkin_date_time) = TO_DATE(s.schedule_time)
AND s.branch = 'Suburb'
""")

display(spark.table("gym_staging.unified_attendance"))

# COMMAND ----------

display(spark.sql("""
SELECT
    branch,
    attendance_status,
    COUNT(*) AS total_records
FROM gym_staging.unified_attendance
GROUP BY branch, attendance_status
ORDER BY branch, attendance_status
"""))

# COMMAND ----------

tables_to_check = [
    "unified_customers",
    "unified_trainers",
    "unified_plans",
    "customer_plans",
    "unified_classes",
    "unified_attendance",
    "rejected_checkins"
]

summary = []

for table in tables_to_check:
    count = spark.table(f"gym_staging.{table}").count()
    summary.append((table, count))

display(spark.createDataFrame(
    summary,
    ["table_name", "total_records"]
))
