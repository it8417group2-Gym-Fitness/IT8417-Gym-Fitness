import os
from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient(os.environ["MONGO_URI"])

db = client["gym_fitness"]
collection = db["member_progress"]

# Aggregation pipeline
pipeline = [
    {
        "$project": {
            "_id": 0,
            "member_id": 1,
            "name": 1,
            "workout_count": {
                "$size": {
                    "$ifNull": ["$workout_logs", []]
                }
            },
            "average_rating": {
                "$avg": "$workout_logs.rating"
            },
            "kudos_count": {
                "$ifNull": ["$kudos", 0]
            }
        }
    },
    {
        "$sort": {
            "workout_count": -1,
            "member_id": 1
        }
    }
]

# Execute aggregation
results = list(collection.aggregate(pipeline))

# Display results
print("MongoDB Member Progress Summary")
print("--------------------------------")

for member in results:
    print("Member ID:", member["member_id"])
    print("Name:", member.get("name"))
    print("Workout Count:", member["workout_count"])
    print("Average Rating:", member.get("average_rating"))
    print("Kudos:", member["kudos_count"])
    print("--------------------------------")

print("Total members:", len(results))

client.close()
