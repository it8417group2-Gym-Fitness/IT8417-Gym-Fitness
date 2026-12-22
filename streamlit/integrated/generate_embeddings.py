import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()

# Load the MiniLM embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to Supabase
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

        # Extract class descriptions
        cur.execute("""
            SELECT class_id, class_name, description
            FROM downtown_gym.class_schedule
            WHERE description IS NOT NULL
            ORDER BY class_id;
        """)

        classes = cur.fetchall()

        # Generate and store embeddings
        for class_id, class_name, description in classes:

            embedding = model.encode(description)

            cur.execute("""
                INSERT INTO downtown_gym.class_embeddings
                    (class_id, description, embedding)
                VALUES (%s, %s, %s)
                ON CONFLICT (class_id)
                DO UPDATE SET
                    description = EXCLUDED.description,
                    embedding = EXCLUDED.embedding;
            """, (class_id, description, embedding))

            print(f"Embedding generated: {class_name}")

        conn.commit()

        print(f"\nSuccessfully stored {len(classes)} embeddings.")