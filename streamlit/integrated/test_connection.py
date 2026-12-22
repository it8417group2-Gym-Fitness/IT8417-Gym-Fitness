import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    sslmode="require",
    connect_timeout=10
) as conn:

    print("Successfully connected to Supabase!")

    with conn.cursor() as cur:
        cur.execute("""
            SELECT COUNT(*)
            FROM downtown_gym.class_schedule;
        """)

        print("Total gym classes:", cur.fetchone()[0])