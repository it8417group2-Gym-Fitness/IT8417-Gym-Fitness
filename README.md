# IT8417-Gym-Fitness

Multi-Database Integration for Gym and Fitness Membership (**IT8417 Advanced Cloud Databases**).
(IT8417 Advanced Cloud Databases – Group 2).

## 1. PostgreSQL – Member A: Noor Rashed

- [Schema Creation](postgresql/PostgreSQL_Two_Schema.txt)
  - Create Downtown Gym and Suburb Branch schemas,
    tables, relationships and constraints.

- [Sample Data](postgresql/PostgreSQL_insert_Data.txt)
  - Populate operational tables with 237 sample records
    and intentional data quality issues.

- [CRUD Operations](postgresql/PostgreSQL_CRUD.txt)
  - Implement CRUD operations for both PostgreSQL schemas.

- [Queries and Views](postgresql/PostgreSQL_Non-trivial_queries_and_views.txt)
  - Implement non-trivial queries and attendance reporting views.

- [Data Verification](postgresql/PostgreSQL_number-recoreds.txt)
  - Verify record counts, duplicate records, missing values,
    inconsistent formats and unmatched session records.

── Diagrams
- [Original PostgreSQL ERD](postgresql/ERD_of_Two_original_Schema.pdf)
    -  Original operational database schemas and relationships.
- [ERD During ETL](postgresql/ERD_of_Two_Schema_durning_ETL.pdf)
    -  Operational schemas highlighting columns excluded during ETL.
- [ERD After ETL](postgresql/ERD_of_Two_Schema_After_ETL.pdf)
    - Integrated Databricks warehouse star schema.

## 2. Databricks – Member B: Rabab Almakna

- [Bronze Layer](databricks/01_Bronze_Layer.py)
  - Extract 237 records from nine PostgreSQL tables.

- [Staging Layer](databricks/02_Staging_Layer.py)
  - Clean the data, remove duplicates, handle missing values and exclude 18 unnecessary columns.

- [Data Reconciliation](databricks/03_Data_Reconciliation.py)
  - Standardize and combine data from both gym branches.

- [Star Schema](databricks/04_Star_Schema.py)
  - Create one fact table and five dimension tables for attendance analysis.

- [Analytical Queries](databricks/05_Analytical_Queries.py)
  - Validate data quality and analyze branch attendance, popular classes and membership plans.

— Diagrams

- [Star Schema ERD](databricks/Star_Schema.png)
  - Shows the fact table, five dimension tables and their relationships.

- [ETL Workflow](databricks/ETL_Workflow.png)
  - Shows the data flow from PostgreSQL through the Bronze, Staging, Reconciliation and Warehouse layers.



## 3. MongoDB – Member C: Jumana Ali
# Member C - MongoDB NoSQL Implementation

**IT8417 Advanced Cloud Databases**

**Project:** Gym & Fitness Membership System  
**Group:** Group 2  
**Responsible Member:** Jumana Ali  
**Role:** MongoDB NoSQL Database and Progress Synchronization

## MongoDB Atlas – Login Details

- **Username:** it8417group2_db_user
- **Password:** 2DNd9TcmLPwvWz48
- **Access Link:** [MongoDB Atlas](https://cloud.mongodb.com/v2/6b28bc19f35d92560b46fa37#/clusters)

## Project Overview

For my part of the project, I used MongoDB Atlas to
manage gym members' workout progress.

I imported 26 Downtown Gym members from PostgreSQL
while keeping their original member IDs.

I also added workout logs, ratings, reviews, kudos
(likes), and trainer notes.

## MongoDB Database

- **Database:** `gym_fitness`
- **Collection:** `member_progress`
- **Total Members:** 26
- **Unique Index:** `member_id_1`

## My Implementation

### 1. Member Import
Imported 26 gym members from PostgreSQL into MongoDB
while preserving their original member IDs.

### 2. Document Extension
Extended member documents with:
- Workout logs
- Ratings
- Reviews
- Kudos (likes)
- Trainer notes

### 3. CRUD Operations
- **Create:** Add workout logs
- **Read:** View member information
- **Update:** Change kudos values
- **Delete:** Remove workout logs

### 4. Aggregation
Used aggregation pipelines to calculate:
- Workout count
- Average workout rating
- Kudos count

### 5. Indexing
Created a unique index on `member_id` to prevent
duplicate member IDs and improve searches.

## Repository Structure

- `mongodb/` - MongoDB implementation scripts
  - `import_members.py`
  - `extend_members.py`
  - `crud_operations.py`
  - `aggregation.py`
  - `indexing.py`

- `mongodb/sync/` - MongoDB to PostgreSQL synchronization
  - `sync_mongo_to_pg.py`
  - `requirements.txt`

## MongoDB to PostgreSQL Synchronization

I used Python to synchronize member progress summaries
from MongoDB Atlas to Supabase PostgreSQL.

The synchronization transfers:
- Member ID
- Workout count
- Average workout rating
- Kudos count

I tested the MongoDB-to-PostgreSQL synchronization twice. Both tests successfully synchronized all 26 member summaries without creating duplicate records.

## Streamlit Dashboard Integration

My MongoDB work was integrated into the group's
Streamlit dashboard.
Users can:
- View gym members
- Select a member
- View workout logs
- Check ratings and reviews
- Add new workouts
- Save workout information to MongoDB

## MongoDB Database Design
MongoDB uses a document-based structure to store member workout progress. Each member has a document identified by their original PostgreSQL member ID. The documents include workout logs, ratings, reviews, kudos, and trainer notes. This design allows workout information to be stored and updated without changing the original PostgreSQL database structure.

## Conclusion

My MongoDB contribution supports the Gym & Fitness
Membership System by managing workout progress and
connecting MongoDB with PostgreSQL and Streamlit.


## 4. pgvector – Member D: Malak Alateya





## 5. Streamlit – Malak Alateya



## 7. Live Dashboard

- **Integrated Streamlit Dashboard:** https://it8417-gym-fitness-integrated.streamlit.app

## 8. Individual Contributions

Individual contributions are documented through the
GitHub commit history of each group member.

## 9. Tutor Access

Detailed platform access and execution instructions
are provided in the separate project solution README.

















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
