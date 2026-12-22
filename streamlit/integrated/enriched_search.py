import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()

model = SentenceTransformer("all-MiniLM-L6-v2")

query = input("Describe your preferred gym class: ")
query_embedding = model.encode(query)

with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    sslmode="require"
) as conn:

    register_vector(conn)

    with conn.cursor() as cur:

        cur.execute("""
            SELECT
                c.class_name,
                e.description,
                t.trainer_name,
                c.schedule_time,
                c.location,
                c.capacity,
                1 - (e.embedding <=> %s) AS similarity
            FROM downtown_gym.class_embeddings e
            JOIN downtown_gym.class_schedule c
                ON e.class_id = c.class_id
            JOIN downtown_gym.trainer t
                ON c.trainer_id = t.trainer_id
            ORDER BY e.embedding <=> %s ASC
            LIMIT 5;
        """, (query_embedding, query_embedding))

        for row in cur.fetchall():

            print(f"\nClass: {row[0]}")
            print(f"Description: {row[1]}")
            print(f"Trainer: {row[2]}")
            print(f"Schedule: {row[3]}")
            print(f"Location: {row[4] or 'Not specified'}")
            print(f"Capacity: {row[5]}")
            print(f"Cosine similarity: {row[6]:.4f}")
            print("-" * 50)