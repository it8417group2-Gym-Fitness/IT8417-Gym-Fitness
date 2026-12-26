# Member C - MongoDB NoSQL Implementation

**IT8417 Advanced Cloud Databases**

**Project:** Gym & Fitness Membership System  
**Group:** Group 2  
**Member:** Jumana Ali  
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

I tested the synchronization twice and confirmed
that 26 member summaries were synchronized without
creating duplicate records.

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
