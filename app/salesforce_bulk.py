import httpx
import time
import csv
import io
from .salesforce import get_access_token, INSTANCE_URL, API_VERSION


def bulk_query(soql: str, limit: int = 20):
    """Run a Bulk API 2.0 query and return list of records."""

    access_token = get_access_token()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # ----------------------------------------
    # 1. Create Bulk Query Job
    # ----------------------------------------
    create_job_url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query"

    payload = {
        "operation": "query",
        "query": f"{soql} LIMIT {limit}"
    }

    job_resp = httpx.post(create_job_url, json=payload, headers=headers)
    job = job_resp.json()
    job_id = job["id"]

    # ----------------------------------------
    # 2. Poll job until complete
    # ----------------------------------------
    job_status_url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query/{job_id}"

    while True:
        status_resp = httpx.get(job_status_url, headers=headers)
        state = status_resp.json()["state"]

        if state in ("JobComplete", "Failed", "Aborted"):
            break

        time.sleep(2)  # wait before polling again

    if state != "JobComplete":
        raise Exception(f"Bulk job failed with state: {state}")

    # ----------------------------------------
    # 3. Download results CSV
    # ----------------------------------------
    result_url = f"{job_status_url}/results"
    result_resp = httpx.get(result_url, headers=headers)

    csv_data = result_resp.text
    csv_reader = csv.DictReader(io.StringIO(csv_data))

    return list(csv_reader)  # return list of dict records
