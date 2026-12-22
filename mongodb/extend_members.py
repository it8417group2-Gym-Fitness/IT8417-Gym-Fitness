import os
from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient(os.environ["MONGO_URI"])

# Select database and collection
db = client["gym_fitness"]
collection = db["member_progress"]

# Select an existing member
member_id = 2

# Add workout information only if it does not exist
workout = {
    "workout_id": "W001",
    "workout_type": "Cardio",
    "rating": 5,
    "review": "Good workout session"
}

# Check that the member exists
member = collection.find_one({"member_id": member_id})

if member is None:
    print("Member not found. Import members first.")

else:
    # Avoid adding the same workout twice
    existing_workouts = member.get("workout_logs", [])

    if not any(
        log.get("workout_id") == "W001"
        for log in existing_workouts
    ):
        collection.update_one(
            {"member_id": member_id},
            {"$push": {"workout_logs": workout}}
        )

    # Add missing extension fields without overwriting existing values
    collection.update_one(
        {"member_id": member_id},
        {
            "$setOnInsert": {}
        },
        upsert=False
    )

    updates = {}

    if "kudos" not in member:
        updates["kudos"] = 4

    if "trainer_notes" not in member:
        updates["trainer_notes"] = "Good progress in cardio training"

    if updates:
        collection.update_one(
            {"member_id": member_id},
            {"$set": updates}
        )

    print("Member extension checked successfully.")
    print("Member ID:", member_id)

client.close()
