import streamlit as st
from pymongo import MongoClient
from datetime import datetime

st.set_page_config(
    page_title="Gym Fitness - MongoDB",
    page_icon="🏋️",
    layout="wide"
)

st.title("Gym & Fitness Membership Dashboard")
st.subheader("MongoDB Member Progress")

# Connect securely using Streamlit secrets
@st.cache_resource
def get_collection():
    client = MongoClient(st.secrets["MONGO_URI"])
    client.admin.command("ping")
    return client["gym_fitness"]["member_progress"]


try:
    collection = get_collection()
except Exception:
    st.error(
        "MongoDB connection failed. "
        "Check MONGO_URI in Streamlit secrets."
    )
    st.stop()

# Display members
members = list(
    collection.find(
        {},
        {"_id": 0}
    ).sort("member_id", 1)
)

st.metric("Total Gym Members", len(members))

if not members:
    st.warning("No members found.")
    st.stop()

# Member selection
member_options = {
    f"{m['member_id']} - {m.get('name', 'Unknown')}": m["member_id"]
    for m in members
}

selected_label = st.selectbox(
    "Select a gym member",
    list(member_options.keys())
)

selected_id = member_options[selected_label]

member = collection.find_one(
    {"member_id": selected_id},
    {"_id": 0}
)

# Display member information
st.subheader("Member Information")

st.write("Member ID:", member["member_id"])
st.write("Name:", member.get("name", "Unknown"))
st.write("Join Date:", member.get("join_date", "Not available"))
st.write("Kudos:", member.get("kudos", 0))

# Display workout logs
st.subheader("Workout Logs")

workouts = member.get("workout_logs", [])

if workouts:
    st.dataframe(workouts, use_container_width=True)

    ratings = [
        w["rating"]
        for w in workouts
        if isinstance(w.get("rating"), (int, float))
    ]

    if ratings:
        average_rating = sum(ratings) / len(ratings)
        st.metric("Average Workout Rating", f"{average_rating:.2f}")
else:
    st.info("No workout logs available for this member.")

# Submit new workout
st.subheader("Add New Workout")

with st.form("workout_form"):
    workout_type = st.selectbox(
        "Workout Type",
        ["Cardio", "Strength Training", "Yoga", "Other"]
    )

    rating = st.slider(
        "Workout Rating",
        min_value=1,
        max_value=5,
        value=5
    )

    review = st.text_area("Workout Review")

    submitted = st.form_submit_button("Save Workout")

    if submitted:
        workout = {
            "workout_id": f"W{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            "workout_type": workout_type,
            "rating": rating,
            "review": review.strip(),
            "created_at": datetime.now()
        }

        collection.update_one(
            {"member_id": selected_id},
            {"$push": {"workout_logs": workout}}
        )

        st.success("Workout added successfully!")
        st.rerun()
