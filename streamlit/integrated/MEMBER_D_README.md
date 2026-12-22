# IT8417 – Gym & Fitness Membership | Dashboard integration

## Run locally
Use the existing group project accounts and the existing local `.env`. The sample
`.env.example` lists the required settings without secrets. Never commit the
actual `.env`, Streamlit secrets, virtual environment, or database credentials.

From the project folder on Windows:
```cmd
venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501. Keep the existing `.streamlit/config.toml` if
present to preserve the team's purple theme.

## Database access and responsibilities
- Supabase PostgreSQL: operational schemas `downtown_gym` and `suburb_branch`;
  use the existing group project and database connection environment variables.
- pgvector: `downtown_gym.class_embeddings`, 384-dimensional MiniLM embeddings.
- Databricks: `workspace.gym_warehouse`, existing SQL warehouse and
  `Gym_ETL_Refresh` job.
- MongoDB Atlas: `gym_fitness.member_progress`; use the group cluster URI.
- MongoDB summaries are upserted to `public.member_progress_summary`.

Tutor access to these services must be arranged by the group using its shared
project account or secure invitations; do not publish passwords or tokens.
Add these instructions to the existing group README, not in place of the other
members' instructions.

## Demonstration
1. Select Downtown and Suburb; verify schedule and location filters.
2. Under Member Attendance Report, select each branch and Combined.
3. Search for "High-intensity morning class" and inspect enriched matches.
4. Load warehouse analytics and verify all three charts.
5. Click Sync Now once; wait for the job and click Check Sync Status.
   On success all charts reload automatically. The attendance chart respects
   the attendance scope; class and plan charts remain group-wide.
6. Select an authorized test member, add a workout with duration and verify
   workout count, rating, and kudos. Each saved workout awards one kudos.
7. Click Sync Member Progress and verify the PostgreSQL summary matches MongoDB.
8. Run connection tests if troubleshooting. Embedding generation and sync
   scripts write to existing shared tables; only run when intended.

## Source files
- app.py: combined Streamlit interface
- mongo_progress.py: MongoDB panel and workout form, adapted from Member C's work
- sync_mongo_to_pg.py: Member C's sync logic adapted for the dashboard's psycopg connection
- generate_embeddings.py, semantic_search.py, enriched_search.py: vector functionality
- test_connection.py, test_databricks.py, test_job.py: connection checks

Commit contributions under each actual contributor's GitHub identity. Merge the
dashboard files into the existing streamlit folder with the team's agreement;
preserve the MongoDB, PostgreSQL and Databricks source directories and history.

Dependency versions are not locked in this file; after testing in the working
environment, record the installed versions for reproducibility.
