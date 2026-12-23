# Databricks notebook source
display(spark.sql("SHOW TABLES"))

# COMMAND ----------

display(spark.sql("SHOW SCHEMAS"))

# COMMAND ----------

display(spark.sql("SHOW TABLES IN gym_warehouse"))

# COMMAND ----------

spark.table("gym_warehouse.fact_attendance").printSchema()
spark.table("gym_warehouse.dim_class").printSchema()
spark.table("gym_warehouse.dim_customer").printSchema()

# COMMAND ----------

# Query 1: Attendance by Branch

display(spark.sql("""
SELECT
    branch,
    SUM(attendance_count) AS total_attendance,
    SUM(present_count) AS total_present,
    ROUND(
        100.0 * SUM(present_count) /
        NULLIF(SUM(attendance_count), 0), 2
    ) AS attendance_rate
FROM gym_warehouse.fact_attendance
GROUP BY branch
ORDER BY attendance_rate DESC
"""))

# COMMAND ----------

# Query 2: Most Popular Gym Classes

display(spark.sql("""
SELECT
    c.class_name,
    SUM(f.attendance_count) AS total_bookings,
    SUM(f.present_count) AS total_present
FROM gym_warehouse.fact_attendance f
JOIN gym_warehouse.dim_class c
    ON f.class_key = c.class_key
GROUP BY c.class_name
ORDER BY total_present DESC
"""))

# COMMAND ----------

spark.table("gym_warehouse.dim_plan").printSchema()

# COMMAND ----------

# Query 3: Attendance by Membership Plan

display(spark.sql("""
SELECT
    p.plan_name,
    SUM(f.attendance_count) AS total_attendance,
    SUM(f.present_count) AS total_present,
    ROUND(
        100.0 * SUM(f.present_count) /
        NULLIF(SUM(f.attendance_count), 0), 2
    ) AS attendance_rate
FROM gym_warehouse.fact_attendance f
JOIN gym_warehouse.dim_plan p
    ON f.plan_key = p.plan_key
GROUP BY p.plan_name
ORDER BY attendance_rate DESC
"""))