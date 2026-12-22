import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()

model = SentenceTransformer("all-MiniLM-L6-v2")

# Get the user's search text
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
                1 - (e.embedding <=> %s) AS similarity
            FROM downtown_gym.class_embeddings e
            JOIN downtown_gym.class_schedule c
                ON e.class_id = c.class_id
            ORDER BY e.embedding <=> %s ASC
            LIMIT 5;
        """, (query_embedding, query_embedding))

        results = cur.fetchall()

        print("\nTop 5 matching classes:\n")

        for name, description, similarity in results:
            print(f"Class: {name}")
            print(f"Description: {description}")
            print(f"Cosine similarity: {similarity:.4f}")
            print("-" * 50)