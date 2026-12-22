# IT8417-Gym-Fitness

Multi-Database Integration for Gym and Fitness Membership (**IT8417 Advanced Cloud Databases**).

## Live Dashboard
- **Streamlit App (MongoDB View):** https://it8417-gym-fitness-vcsyd42rz8ecsg5d3zcbcj.streamlit.app

## Repository Structure
- `mongodb/` — Member import, extension, CRUD, aggregation, and indexing scripts
  - `import_members.py`
  - `extend_members.py`
  - `crud_operations.py`
  - `aggregation.py`
  - `indexing.py`
- `mongodb/sync/` — MongoDB → PostgreSQL synchronization (`sync_mongo_to_pg.py`, `requirements.txt`)
- `streamlit/` — Streamlit dashboard (`app.py`, `requirements.txt`)

## Platform Access (Tutor / Group)
- **Supabase PostgreSQL:** Project `it8417-gym-fitness` (`downtown_gym`, `suburb_branch`, `public.member_progress_summary`)
- **MongoDB Atlas:** Org `it8417's Org`, Project `Project 0`, Cluster `GymFitnessCluster`, Database `gym_fitness`, Collection `member_progress` (unique index `member_id_1`)
- **Databricks Warehouse:** *(Teammate to add workspace/catalog details)*
- **GitHub & Streamlit:** Depersonalized group account credentials provided separately in the submission README.

## How to Run Locally (No Secrets in Git)
```bash
pip install -r streamlit/requirements.txt
pip install -r mongodb/sync/requirements.txt
```## Integrated Streamlit Dashboard – Member D

The integrated dashboard combines PostgreSQL, pgvector,
Databricks and MongoDB functionality in one application.

[Dashboard source code](streamlit/integrated/)

[Installation and execution guide](streamlit/integrated/MEMBER_D_README.md)

```
Set environment variables / `.streamlit/secrets.toml` locally (`MONGODB_URI`, `MONGO_DB`, `SUPABASE_PG_DSN`), then run:
```bash
python mongodb/sync/sync_mongo_to_pg.py
streamlit run streamlit/app.py
```

## Member C (MongoDB / NoSQL) Summary
- Imported 26 members from PostgreSQL (`downtown_gym.member`) preserving `member_id`.
- Extended member records with `workout_logs`, `kudos`, and `trainer_notes`.
- Completed CRUD operations, aggregation pipeline (`workout_count`, `average_rating`, `kudos_count`), unique indexing (`member_id_1`), PostgreSQL sync, and deployed the MongoDB Streamlit view.
