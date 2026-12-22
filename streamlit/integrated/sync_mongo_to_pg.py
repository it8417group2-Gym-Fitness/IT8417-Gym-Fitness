import os
from datetime import datetime, timezone
import psycopg
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

PIPELINE = [
    {
        "$project": {
            "_id": 0,
            "member_id": 1,
            "workout_log_count": {
                "$size": {"$ifNull": ["$workout_logs", []]}
            },
            "kudos_count": {"$ifNull": ["$kudos", 0]},
            "average_rating": {"$avg": "$workout_logs.rating"}
        }
    },
    {"$sort": {"member_id": 1}}
]


def sync_mongo_to_pg():

    with MongoClient(os.getenv("MONGO_URI")) as client:
        collection = client["gym_fitness"]["member_progress"]
        rows = list(collection.aggregate(PIPELINE))

    now_utc = datetime.now(timezone.utc)

    payload = [
        (
            r["member_id"],
            r["workout_log_count"],
            r["kudos_count"],
            r["average_rating"],
            now_utc
        )
        for r in rows
    ]

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="require"
    ) as conn:

        with conn.cursor() as cur:

            cur.executemany("""
                INSERT INTO public.member_progress_summary (
                    member_id,
                    workout_log_count,
                    kudos_count,
                    average_rating,
                    last_synced_at
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (member_id) DO UPDATE SET
                    workout_log_count = EXCLUDED.workout_log_count,
                    kudos_count = EXCLUDED.kudos_count,
                    average_rating = EXCLUDED.average_rating,
                    last_synced_at = EXCLUDED.last_synced_at;
            """, payload)

    return len(payload)


if __name__ == "__main__":
    count = sync_mongo_to_pg()
    print(f"Successfully synchronized {count} member summaries.")