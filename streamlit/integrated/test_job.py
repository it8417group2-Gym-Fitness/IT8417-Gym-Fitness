import os
import requests
from dotenv import load_dotenv

load_dotenv()

host = os.getenv("DATABRICKS_HOST")
token = os.getenv("DATABRICKS_TOKEN")
job_id = int(os.getenv("DATABRICKS_JOB_ID"))

response = requests.get(
    f"https://{host}/api/2.2/jobs/get",
    headers={"Authorization": f"Bearer {token}"},
    params={"job_id": job_id},
    timeout=30
)

if response.status_code == 200:
    job = response.json()
    print("Successfully connected to ETL job!")
    print("Job name:", job["settings"]["name"])
    print("Job ID:", job["job_id"])
else:
    print("Connection failed:", response.status_code)