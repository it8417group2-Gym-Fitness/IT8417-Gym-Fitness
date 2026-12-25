Member C: MongoDB NoSQL Implementation

Project: IT8417 Gym & Fitness Membership System
Group: Group 2
Member: Jumana Ali
Role: NoSQL Database and Member Progress Synchronization
Technologies: MongoDB Atlas, Python, PostgreSQL (Supabase), Streamlit

1. Overview

For my part of the project, I used MongoDB Atlas to store and manage gym members' workout progress. I imported 26 members from PostgreSQL while keeping their original member IDs.

I also extended the member documents with workout logs, ratings, reviews, kudos (likes), and trainer notes.

2. MongoDB Database
Database Name: gym_fitness
Collection Name: member_progress
Total Members: 26
Unique Index: member_id_1

MongoDB was selected because it allows workout information to be stored inside member documents without creating many separate tables.

3. My Implementation
Data Import

I exported 26 members from the downtown_gym.member table in Supabase as a CSV file and manually imported them into MongoDB Atlas.

I preserved the original member IDs, names, and joining dates.

Document Extension

I added additional information to the member documents, including:

Workout logs
Workout ratings
Reviews
Kudos (likes)
Trainer notes
CRUD Operations

I demonstrated the four MongoDB operations:

Create: Add a workout log.
Read: Retrieve member information.
Update: Change a member's kudos count.
Delete: Remove a workout log without deleting the member.
Aggregation

I used MongoDB aggregation pipelines to calculate:

Total workout count
Average workout rating
Kudos count
Indexing

I created a unique index on member_id to prevent duplicate member IDs and improve member searches.

4. Python Scripts

The mongodb folder contains the following scripts:

File	Purpose
import_members.py	Import member records into MongoDB
extend_members.py	Add workout information to member documents
crud_operations.py	Demonstrate CRUD operations
aggregation.py	Calculate member workout statistics
indexing.py	Create the unique member ID index

The import and extension scripts support repeating the initial database setup. The original data import was completed manually using a CSV file.

5. MongoDB to PostgreSQL Synchronization

I used sync_mongo_to_pg.py to synchronize member progress summaries from MongoDB back to PostgreSQL.

The synchronization transfers:

Member ID
Workout count
Average workout rating
Kudos count

I tested the synchronization twice and confirmed that 26 member summaries were transferred successfully without creating duplicate records.

The synchronization uses the pg8000 PostgreSQL driver.

6. Streamlit Dashboard Integration

My MongoDB implementation was connected to the group's Streamlit dashboard.

The dashboard allows users to:

View all 26 gym members.
Select a member.
View workout information.
Check ratings and reviews.
Add new workouts.
Save workout information directly to MongoDB.
7. Conclusion

My MongoDB contribution supports the Gym & Fitness Membership System by storing member workout information and allowing users to track their progress.

I also connected MongoDB with PostgreSQL through synchronization and supported the Streamlit dashboard integration.

This completes my Member C responsibilities for the project.
