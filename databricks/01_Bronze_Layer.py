# Databricks notebook source
print("Databricks is working")

# COMMAND ----------

import socket

host = "aws-1-ap-southeast-2.pooler.supabase.com"
port = 5432

with socket.create_connection((host, port), timeout=10):
    print("Supabase server is reachable")

# COMMAND ----------

host = "aws-1-ap-southeast-2.pooler.supabase.com"
port = 5432
database = "postgres"
username = "postgres.zendduluesthsfxqpcit"

jdbc_url = f"jdbc:postgresql://{host}:{port}/{database}?sslmode=require"

# COMMAND ----------

password = dbutils.secrets.get(
    scope="gym_secrets",
    key="postgres_password"
)

print("Password retrieved successfully")

# COMMAND ----------

test_df = (
    spark.read.format("jdbc")
    .option("url", jdbc_url)
    .option("dbtable", "downtown_gym.member")
    .option("user", username)
    .option("password", password)
    .option("driver", "org.postgresql.Driver")
    .option("connectTimeout", "15")
    .option("socketTimeout", "30")
    .load()
)

print("Total members:", test_df.count())

# COMMAND ----------

spark.sql("CREATE SCHEMA IF NOT EXISTS gym_bronze")

print("Bronze schema created")

# COMMAND ----------

test_df.write.format("delta") \
    .mode("overwrite") \
    .saveAsTable("gym_bronze.downtown_member")

print("Member table saved successfully")

# COMMAND ----------

display(spark.table("gym_bronze.downtown_member"))

# COMMAND ----------

source_tables = {
    "downtown_gym": [
        "membership_plan",
        "member",
        "trainer",
        "class_schedule",
        "attendance"
    ],
    "suburb_branch": [
        "client",
        "instructor",
        "session",
        "checkin"
    ]
}

for schema, tables in source_tables.items():
    for table in tables:

        df = (
            spark.read.format("jdbc")
            .option("url", jdbc_url)
            .option("dbtable", f"{schema}.{table}")
            .option("user", username)
            .option("password", password)
            .option("driver", "org.postgresql.Driver")
            .option("connectTimeout", "15")
            .option("socketTimeout", "30")
            .load()
        )

        branch = schema.split("_")[0]
        target = f"gym_bronze.{branch}_{table}"

        df.write.format("delta").mode("overwrite").saveAsTable(target)

        print(f"{target}: {spark.table(target).count()} records")

# COMMAND ----------

display(spark.sql("SHOW TABLES IN gym_bronze"))
