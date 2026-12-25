# IT8417-Gym-Fitness

Multi-Database Integration for Gym and Fitness Membership (**IT8417 Advanced Cloud Databases**).

── postgresql/ Member A Noor
PostgreSQL_Two_Schema.txt
- Create Downtown Gym and Suburb Branch PostgreSQL schemas with their tables
 
PostgreSQL_insert_Data.txt
- Populate operational tables with sample data and intentional data quality issues
PostgreSQL_CRUD.txt
- Implement CRUD operations for both PostgreSQL schemas
PostgreSQL_Non-trivial_queries_and_views.txt
- Implement reporting queries and attendance summary views
PostgreSQL_number-recoreds.txt
- Document PostgreSQL setup and tutor access instructions

── Diagrams
- ERD_of_Two_ original_Schema.pdf
- ERD_of_Two_ Schema_durning_ETL.pdf
- ERD_of_Two_ Schema_After_ETL.pdf

── databricks/Member B Rabab



── Diagrams



── mongodb/Member C Jumana



── pgvector/Member D Malak





── streamlit/ Member D Malak




















## Live Dashboard
- **Integrated Streamlit Dashboard:** https://it8417-gym-fitness-integrated.streamlit.app
  
## Repository Structure
- `mongodb/` — Member import, extension, CRUD, aggregation, and indexing scripts
  - `import_members.py`
  - `extend_members.py`
  - `crud_operations.py`
  - `aggregation.py`
  - `indexing.py`
- `mongodb/sync/` — MongoDB → PostgreSQL synchronization (`sync_mongo_to_pg.py`, `requirements.txt`)
- `streamlit/` — Streamlit dashboard (`app.py`, `requirements.txt`)
- `streamlit/integrated/` — Member D: Integrated dashboard, pgvector embedding generation, semantic search, and synchronization scripts.

## Platform Access (Tutor / Group)
- **Supabase PostgreSQL:** Project `it8417-gym-fitness` (`downtown_gym`, `suburb_branch`, `public.member_progress_summary`)
- **MongoDB Atlas:** Org `it8417's Org`, Project `Project 0`, Cluster `GymFitnessCluster`, Database `gym_fitness`, Collection `member_progress` (unique index `member_id_1`)
- **Databricks Warehouse:** - [Member B README](databricks/Member_B_README.md)
  - Schemas: `gym_bronze`, `gym_staging`, `gym_warehouse`
  - ETL Job: `Gym_ETL_Refresh`
- **GitHub & Streamlit:** Depersonalized group account credentials provided separately in the submission README.

## How to Run Locally (No Secrets in Git)
```bash
pip install -r streamlit/requirements.txt
pip install -r mongodb/sync/requirements.txt
```

Set environment variables / `.streamlit/secrets.toml` locally (`MONGODB_URI`, `MONGO_DB`, `SUPABASE_PG_DSN`), then run:
```bash
python mongodb/sync/sync_mongo_to_pg.py
streamlit run streamlit/app.py
```
## Member B - Databricks Analytical Data Warehouse

### Source Code
- [Bronze Layer](databricks/01_Bronze_Layer.py)
- [Staging Layer](databricks/02_Staging_Layer.py)
- [Data Reconciliation](databricks/03_Data_Reconciliation.py)
- [Star Schema](databricks/04_Star_Schema.py)
- [Analytical Queries](databricks/05_Analytical_Queries.py)
  
### Diagrams
- [ETL Workflow](databricks/ETL_Workflow.png)
- [Star Schema Diagram](databricks/Star_Schema.png)


## Member C (MongoDB / NoSQL) Summary
- Imported 26 members from PostgreSQL (`downtown_gym.member`) preserving `member_id`.
- Extended member records with `workout_logs`, `kudos`, and `trainer_notes`.
- Completed CRUD operations, aggregation pipeline (`workout_count`, `average_rating`, `kudos_count`), unique indexing (`member_id_1`), PostgreSQL sync, and deployed the MongoDB Streamlit view.

## Member D – Malak Alateya

### Vector Database (pgvector)

- Implemented the pgvector extension in Supabase PostgreSQL.
- Generated 384-dimensional embeddings using all-MiniLM-L6-v2.
- Stored 25 class embeddings in downtown_gym.class_embeddings.
- Implemented cosine similarity search to retrieve the top five matching classes.
- Enriched search results through relational joins with trainer, schedule, location, and capacity details.

### Integrated Streamlit Dashboard

- PostgreSQL class schedules for Downtown Gym and Suburb Branch.
- Interactive class filtering by location.
- Smart class search using pgvector.
- Member attendance reporting for both branches.
- Databricks warehouse analytics and visualizations.
- PostgreSQL-to-Databricks ETL synchronization.
- MongoDB member progress, workout logs, ratings, and kudos.
- MongoDB-to-PostgreSQL member progress synchronization.

### Source Code

- [Integrated Dashboard](./streamlit/integrated/app.py)
- [Embedding Generation](./streamlit/integrated/generate_embeddings.py)
- [Semantic Search](./streamlit/integrated/semantic_search.py)
- [Enriched Search](./streamlit/integrated/enriched_search.py)
- [MongoDB Integration](./streamlit/integrated/mongo_progress.py)
- [Member Progress Synchronization](./streamlit/integrated/sync_mongo_to_pg.py)
- [Dependencies](./streamlit/integrated/requirements.txt)
- [Setup Instructions](./streamlit/integrated/MEMBER_D_README.md)

### Platform Access

- [Live Streamlit Dashboard](https://it8417-gym-fitness-integrated.streamlit.app)
- [Supabase PostgreSQL and pgvector](https://supabase.com/dashboard/project/zendduluesthsfxqpcit)

### Individual GitHub Contributions

- Contributor: Malak Alateya (@malak876)
- Role: Member D – pgvector and Streamlit Integration
- Implementation commit: c46d8ff
- Documentation commit: c0cb676
- Merged Pull Request: #1
