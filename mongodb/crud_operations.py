import os
from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient(os.environ["MONGO_URI"])
db = client["gym_fitness"]
collection = db["member_progress"]

member_id = 2
test_workout_id = "CRUD_TEST_001"

try:
    # Check that the member exists
    member = collection.find_one({"member_id": member_id})

    if member is None:
        print("Member ID 2 was not found.")

    else:
        # CREATE: Add a temporary workout
        # Only add it if it does not already exist
        collection.update_one(
            {
                "member_id": member_id,
                "workout_logs.workout_id": {"$ne": test_workout_id}
            },
            {
                "$push": {
                    "workout_logs": {
                        "workout_id": test_workout_id,
                        "workout_type": "Cardio",
                        "rating": 5,
                        "review": "CRUD test workout"
                    }
                }
            }
        )

        print("CREATE: Temporary workout added.")

        # READ: Retrieve the member
        member = collection.find_one(
            {"member_id": member_id},
            {"_id": 0}
        )

        print("READ:", member)

        # UPDATE: Change the temporary workout rating
        collection.update_one(
            {
                "member_id": member_id,
                "workout_logs.workout_id": test_workout_id
            },
            {
                "$set": {
                    "workout_logs.$.rating": 4
                }
            }
        )

        print("UPDATE: Temporary workout rating changed to 4.")

        # DELETE: Remove only the temporary workout
        collection.update_one(
            {"member_id": member_id},
            {
                "$pull": {
                    "workout_logs": {
                        "workout_id": test_workout_id
                    }
                }
            }
        )

        print("DELETE: Temporary workout removed.")

        print("CRUD demonstration completed.")

finally:
    client.close()
