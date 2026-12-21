import os
from datetime import datetime, timezone
import psycopg
from pymongo import MongoClient

MONGO_URI = os.environ["MONGODB_URI"]
PG_DSN = os.environ["SUPABASE_PG_DSN"]

PIPELINE = [
    {
        "$project": {
            "_id": 0,
            "member_id": 1,
            "workout_log_count": {"$size": {"$ifNull": ["$workout_logs", []]}},
            "kudos_count": {"$ifNull": ["$kudos", 0]},
            "average_rating": {"$avg": "$workout_logs.rating"},
        }
    },
    {"$sort": {"member_id": 1}},
]


def sync_mongo_to_pg() -> int:
    with MongoClient(MONGO_URI) as mongo_client, psycopg.connect(PG_DSN) as pg_conn:
        col = mongo_client["gym_fitness"]["member_progress"]
        rows = list(col.aggregate(PIPELINE))

        upsert_sql = """
            INSERT INTO public.member_progress_summary (
                member_id, workout_log_count, kudos_count, average_rating, last_synced_at
            )
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (member_id) DO UPDATE SET
                workout_log_count = EXCLUDED.workout_log_count,
                kudos_count       = EXCLUDED.kudos_count,
                average_rating    = EXCLUDED.average_rating,
                last_synced_at    = EXCLUDED.last_synced_at;
        """

        now_utc = datetime.now(timezone.utc)
        payload = [
            (
                r["member_id"],
                r["workout_log_count"],
                r["kudos_count"],
                r["average_rating"],
                now_utc,
            )
            for r in rows
        ]

        with pg_conn.cursor() as cur:
            cur.executemany(upsert_sql, payload)
        pg_conn.commit()
    return len(payload)


if __name__ == "__main__":
    count = sync_mongo_to_pg()
    print(f"Synced {count} member summaries.")
