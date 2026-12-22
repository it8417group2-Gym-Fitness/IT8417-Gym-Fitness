import csv
import os
from datetime import datetime
from pymongo import MongoClient, UpdateOne

# Connect to MongoDB Atlas
mongo_uri = os.environ["MONGO_URI"]
client = MongoClient(mongo_uri)

# Select database and collection
db = client["gym_fitness"]
collection = db["member_progress"]

# Read exported PostgreSQL member records
operations = []

with open("gym_members.csv", "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        member_id = int(row["member_id"])

        member = {
            "member_id": member_id,
            "name": row["name"],
            "join_date": datetime.strptime(
                row["join_date"][:10], "%Y-%m-%d"
            )
        }

        # Preserve existing MongoDB workout information
        operations.append(
            UpdateOne(
                {"member_id": member_id},
                {"$set": member},
                upsert=True
            )
        )

if operations:
    result = collection.bulk_write(operations)

    print("Members processed:", len(operations))
    print("New members inserted:", result.upserted_count)
    print("Existing members matched:", result.matched_count)
else:
    print("No member records found.")

client.close()

