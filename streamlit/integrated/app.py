import os
import streamlit as st
import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Gym & Fitness Dashboard",
    layout="wide"
)

# Database connection
def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="require"
    )

# Execute SQL queries
def run_query(query):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [col.name for col in cur.description]
            return pd.DataFrame(cur.fetchall(), columns=columns)

# Dashboard heading
st.title("Gym & Fitness Membership")

# Branch selection
branch = st.sidebar.radio(
    "Select Gym Branch",
    ["Downtown Gym", "Suburb Branch"]
)

try:

    if branch == "Downtown Gym":

        st.header("Downtown Gym")

        query = """
            SELECT c.class_name, t.trainer_name,
                   c.schedule_time, c.location, c.capacity
            FROM downtown_gym.class_schedule c
            JOIN downtown_gym.trainer t
                ON c.trainer_id = t.trainer_id
            ORDER BY c.schedule_time;
        """

    else:

        st.header("Suburb Branch")

        query = """
            SELECT s.session_name, i.instructor_name,
                   s.session_date, s.session_time,
                   s.room_number, s.max_spots
            FROM suburb_branch.session s
            JOIN suburb_branch.instructor i
                ON s.inst_id = i.inst_id
            ORDER BY s.session_date, s.session_time;
        """

    data = run_query(query)

    st.success("Connected to PostgreSQL")
    st.metric("Total Classes / Sessions", len(data))

    if branch == "Downtown Gym":
        locations = (
            data["location"]
            .fillna("Not specified")
            .str.strip()
            .str.title()
        )
    else:
        locations = (
            "Room " + data["room_number"].astype(str)
        )

    options = ["All Locations"] + sorted(
        locations.unique().tolist()
    )

    selected_location = st.selectbox(
        "Filter by Location",
        options
    )

    filtered_data = data

    if selected_location != "All Locations":
        filtered_data = data[locations == selected_location]

    st.metric("Matching Classes / Sessions", len(filtered_data))

    st.dataframe(filtered_data, hide_index=True)

except Exception:
    st.error("Database connection or query failed.")
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

st.divider()
st.header("Smart Class Search")
st.caption("Search Downtown Gym classes using semantic similarity.")

search_text = st.text_input(
    "Describe your preferred gym class",
    placeholder="e.g. High-intensity morning class"
)

if st.button("Search Classes"):

    if not search_text.strip():
        st.warning("Please enter a class description.")

    else:

        try:
            with st.spinner("Finding matching classes..."):

                model = load_model()
                query_embedding = model.encode(search_text)

                with get_connection() as conn:
                    register_vector(conn)

                    with conn.cursor() as cur:

                        cur.execute("""
                            SELECT
                                c.class_name,
                                e.description,
                                t.trainer_name,
                                c.schedule_time,
                                c.location,
                                c.capacity,
                                ROUND(
                                    (1 - (e.embedding <=> %s))::numeric,
                                    4
                                ) AS similarity
                            FROM downtown_gym.class_embeddings e
                            JOIN downtown_gym.class_schedule c
                                ON e.class_id = c.class_id
                            JOIN downtown_gym.trainer t
                                ON c.trainer_id = t.trainer_id
                            ORDER BY e.embedding <=> %s ASC
                            LIMIT 5;
                        """, (query_embedding, query_embedding))

                        columns = [
                            col.name for col in cur.description
                        ]

                        results = pd.DataFrame(
                            cur.fetchall(),
                            columns=columns
                        )

                st.success("Top matching classes found!")
                st.dataframe(results, hide_index=True)

        except Exception:
            st.error("Semantic search failed.")
st.divider()
st.header("Member Attendance Report")

attendance_scope = st.selectbox(
    "Filter Attendance by Branch",
    ["Combined", "Downtown Gym", "Suburb Branch"],
    key="attendance_scope"
)

report_queries = {
    "Downtown Gym": """
        SELECT *
        FROM downtown_gym.v_member_attendance_summary
        ORDER BY present_count DESC;
    """,
    "Suburb Branch": """
        SELECT *
        FROM suburb_branch.v_client_checkin_summary
        ORDER BY checked_in_count DESC;
    """
}

# Keep the original views separate so their different schemas remain readable.
for report_branch, report_query in report_queries.items():
    if attendance_scope not in ("Combined", report_branch):
        continue
    try:
        report_data = run_query(report_query)
        st.subheader(report_branch)
        st.dataframe(report_data, hide_index=True)
    except Exception:
        st.error(f"Could not retrieve the {report_branch} attendance report.")

from databricks import sql as dbsql
import plotly.express as px

# Databricks connection
def run_databricks_query(query):

    with dbsql.connect(
        server_hostname=os.getenv("DATABRICKS_HOST"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_TOKEN"),
        catalog=os.getenv("DATABRICKS_CATALOG"),
        schema=os.getenv("DATABRICKS_SCHEMA")
    ) as conn:

        with conn.cursor() as cur:
            cur.execute(query)
            columns = [col[0] for col in cur.description]

            return pd.DataFrame(
                cur.fetchall(),
                columns=columns
            )

st.divider()
st.header("Databricks Warehouse Analytics")

refresh_pending = st.session_state.pop("warehouse_refresh_pending", False)
if st.button("Load Warehouse Analytics") or refresh_pending:

    try:
        with st.spinner("Loading warehouse analytics..."):

            # Query 1: Attendance by Branch
            branch_data = run_databricks_query("""
                SELECT branch,
                    SUM(attendance_count) AS total_attendance,
                    SUM(present_count) AS total_present,
                    ROUND(
                        100.0 * SUM(present_count) /
                        NULLIF(SUM(attendance_count), 0), 2
                    ) AS attendance_rate
                FROM workspace.gym_warehouse.fact_attendance
                GROUP BY branch
                ORDER BY attendance_rate DESC
            """)

            # Query 2: Most Popular Gym Classes
            class_data = run_databricks_query("""
                SELECT c.class_name,
                    SUM(f.attendance_count) AS total_bookings,
                    SUM(f.present_count) AS total_present
                FROM workspace.gym_warehouse.fact_attendance f
                JOIN workspace.gym_warehouse.dim_class c
                    ON f.class_key = c.class_key
                GROUP BY c.class_name
                ORDER BY total_present DESC
            """)

            # Query 3: Attendance by Membership Plan
            plan_data = run_databricks_query("""
                SELECT p.plan_name,
                    SUM(f.attendance_count) AS total_attendance,
                    SUM(f.present_count) AS total_present,
                    ROUND(
                        100.0 * SUM(f.present_count) /
                        NULLIF(SUM(f.attendance_count), 0), 2
                    ) AS attendance_rate
                FROM workspace.gym_warehouse.fact_attendance f
                JOIN workspace.gym_warehouse.dim_plan p
                    ON f.plan_key = p.plan_key
                GROUP BY p.plan_name
                ORDER BY attendance_rate DESC
            """)

            branch_data["attendance_rate"] = pd.to_numeric(
                branch_data["attendance_rate"]
            )

            plan_data["attendance_rate"] = pd.to_numeric(
                plan_data["attendance_rate"]
            )

            st.session_state["warehouse_analytics"] = (
                branch_data, class_data, plan_data
            )
            st.session_state["warehouse_refreshed_after_sync"] = refresh_pending

    except Exception:
        st.session_state.pop("warehouse_analytics", None)
        st.session_state.pop("warehouse_refreshed_after_sync", None)
        st.error("Unable to load Databricks analytics. Use Load Warehouse Analytics to retry.")

if "warehouse_analytics" in st.session_state:

    branch_data, class_data, plan_data = (
        st.session_state["warehouse_analytics"]
    )

    st.success("Connected to Databricks")

    if st.session_state.get("warehouse_refreshed_after_sync"):
        st.success("Warehouse charts refreshed after synchronization.")

    st.subheader("Attendance by Branch")

    # The warehouse uses Downtown/Suburb; support the displayed full labels too.
    selected_branch_data = branch_data
    if attendance_scope != "Combined":
        branch_names = branch_data["branch"].astype(str).str.strip().str.lower()
        aliases = {
            "Downtown Gym": ["downtown", "downtown gym", "downtown_gym"],
            "Suburb Branch": ["suburb", "suburb branch", "suburb_branch"]
        }
        selected_branch_data = branch_data[branch_names.isin(aliases[attendance_scope])]

    total = pd.to_numeric(selected_branch_data["total_attendance"], errors="coerce").sum()
    present = pd.to_numeric(selected_branch_data["total_present"], errors="coerce").sum()
    if total > 0:
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Attendance Records", int(total))
        col_b.metric("Present", int(present))
        col_c.metric("Attendance Rate", f"{100 * present / total:.2f}%")
    elif selected_branch_data.empty:
        st.info("No attendance data available for the selected branch.")

    fig1 = px.bar(
        selected_branch_data,
        x="branch",
        y="attendance_rate",
        text="attendance_rate",
        color_discrete_sequence=["#A78BDA"]
    )

    fig1.update_yaxes(range=[0, 100], title="Attendance Rate (%)")
    st.plotly_chart(fig1)
    st.dataframe(selected_branch_data, hide_index=True)

    st.subheader("Most Popular Gym Classes")
    st.caption("All branches combined.")

    fig2 = px.bar(
        class_data,
        x="class_name",
        y="total_present",
        color_discrete_sequence=["#B59ADE"]
    )

    st.plotly_chart(fig2)
    st.dataframe(class_data, hide_index=True)

    st.subheader("Attendance by Membership Plan")
    st.caption("All branches combined.")

    fig3 = px.bar(
        plan_data,
        x="plan_name",
        y="attendance_rate",
        color_discrete_sequence=["#C5A8ED"]
    )

    fig3.update_yaxes(range=[0, 100], title="Attendance Rate (%)")
    st.plotly_chart(fig3)
    st.dataframe(plan_data, hide_index=True)
import requests

st.divider()
st.header("Data Synchronization")
st.caption("Refresh the Databricks data warehouse.")

jobs_url = f"https://{os.getenv('DATABRICKS_HOST')}/api/2.2/jobs"

headers = {
    "Authorization": f"Bearer {os.getenv('DATABRICKS_TOKEN')}"
}

def get_attendance_count():
    data = run_databricks_query("""
        SELECT COUNT(*) AS total
        FROM workspace.gym_warehouse.fact_attendance
    """)
    return int(data.iloc[0, 0])

if "sync_running" not in st.session_state:
    st.session_state.sync_running = False

if st.button(
    "Sync Now",
    disabled=st.session_state.sync_running,
    type="primary"
):
    try:
        before = get_attendance_count()

        response = requests.post(
            f"{jobs_url}/run-now",
            headers=headers,
            json={
                "job_id": int(os.getenv("DATABRICKS_JOB_ID"))
            },
            timeout=30
        )

        response.raise_for_status()

        st.session_state.sync_run_id = response.json()["run_id"]
        st.session_state.before_count = before
        st.session_state.sync_running = True
        st.session_state.sync_status = "PROCESSING"
        st.session_state.pop("after_count", None)
        st.session_state.pop("warehouse_refreshed_after_sync", None)
        st.rerun()

    except Exception:
        st.error("Could not start synchronization. Check Databricks runs before retrying.")

if "sync_run_id" in st.session_state:

    st.write("Run ID:", st.session_state.sync_run_id)

    if st.button("Check Sync Status"):
        try:
            response = requests.get(
                f"{jobs_url}/runs/get",
                headers=headers,
                params={
                    "run_id": st.session_state.sync_run_id
                },
                timeout=30
            )

            response.raise_for_status()

            state = response.json()["state"]
            lifecycle = state["life_cycle_state"]
            result = state.get("result_state")

            if result == "SUCCESS":
                st.session_state.after_count = get_attendance_count()
                st.session_state.sync_status = "SUCCESS"
                st.session_state.sync_running = False
                st.session_state.pop("warehouse_analytics", None)
                st.session_state["warehouse_refresh_pending"] = True

            elif lifecycle in (
                "TERMINATED", "SKIPPED", "INTERNAL_ERROR"
            ):
                st.session_state.sync_status = result or lifecycle
                st.session_state.sync_running = False

            else:
                st.session_state.sync_status = lifecycle

            st.rerun()

        except Exception:
            st.error("Could not check synchronization status.")

    status = st.session_state.get("sync_status", "PROCESSING")

    st.write("Job Status:", status)

    if status == "SUCCESS":
        st.success("Data synchronization completed successfully!")

    elif st.session_state.sync_running:
        st.info("Synchronization in progress.")

    else:
        st.error(f"Synchronization status: {status}")

    col1, col2 = st.columns(2)

    col1.metric(
        "Records Before Sync",
        st.session_state.before_count
    )

    if "after_count" in st.session_state:
        col2.metric(
            "Records After Sync",
            st.session_state.after_count,
            delta=st.session_state.after_count -
                  st.session_state.before_count
        )
from mongo_progress import render_member_progress

st.divider()
render_member_progress()
from sync_mongo_to_pg import sync_mongo_to_pg

st.divider()
st.subheader("Member Progress Synchronization")
st.caption("Sync MongoDB member statistics to PostgreSQL.")

if st.button("Sync Member Progress", type="primary"):
    try:
        with st.spinner("Synchronizing member progress..."):
            count = sync_mongo_to_pg()

        st.success(
            f"Successfully synchronized {count} member summaries."
        )

    except Exception:
        st.error("Member progress synchronization failed.")

try:
    st.dataframe(
        run_query("""
            SELECT *
            FROM public.member_progress_summary
            ORDER BY member_id;
        """),
        hide_index=True
    )
except Exception:
    st.error("Could not retrieve synchronized member summaries.")
