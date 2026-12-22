import os
from pymongo import MongoClient, ASCENDING

# Connect to MongoDB Atlas
client = MongoClient(os.environ["MONGO_URI"])

db = client["gym_fitness"]
collection = db["member_progress"]

# Create a unique index on member_id
index_name = collection.create_index(
    [("member_id", ASCENDING)],
    unique=True,
    name="member_id_1"
)

print("Index created or already exists:", index_name)

# Display all indexes
print("\nMongoDB Indexes:")

for index in collection.list_indexes():
    print(index)

# Test searching by member ID
member = collection.find_one(
    {"member_id": 2},
    {"_id": 0, "member_id": 1, "name": 1}
)

print("\nMember search result:")
print(member)

client.close()
