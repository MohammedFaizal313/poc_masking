import httpx
import csv
import time
from backend.salesforce import get_salesforce_session, API_VERSION


def bulk_update_from_csv(
    object_name: str,
    csv_file_path: str,
    operation: str = "update"
):
    """
    Push masked CSV data back to Salesforce using Bulk API 2.0
    """

    session = get_salesforce_session()
    instance_url = session["instance_url"]
    headers = {
        "Authorization": f"Bearer {session['access_token']}",
        "Content-Type": "application/json"
    }

    # 1️⃣ Create Bulk Job
    job_url = f"{instance_url}/services/data/{API_VERSION}/jobs/ingest"

    job_payload = {
        "object": object_name,
        "operation": operation,
        "contentType": "CSV",
        "lineEnding": "CRLF"
    }

    resp = httpx.post(job_url, headers=headers, json=job_payload)
    resp.raise_for_status()
    job_id = resp.json()["id"]

    # 2️⃣ Upload CSV data
    upload_url = f"{job_url}/{job_id}/batches"

    with open(csv_file_path, "rb") as f:
        upload_headers = {
            "Authorization": headers["Authorization"],
            "Content-Type": "text/csv"
        }
        upload_resp = httpx.put(upload_url, headers=upload_headers, content=f)
        upload_resp.raise_for_status()

    # 3️⃣ Close job
    close_url = f"{job_url}/{job_id}"
    close_payload = {"state": "UploadComplete"}
    close_resp = httpx.patch(close_url, headers=headers, json=close_payload)
    close_resp.raise_for_status()

    # 4️⃣ Poll job status
    status_url = close_url
    while True:
        status_resp = httpx.get(status_url, headers=headers)
        status_resp.raise_for_status()
        state = status_resp.json()["state"]

        if state in ("JobComplete", "Failed", "Aborted"):
            return {
                "job_id": job_id,
                "state": state,
                "stats": status_resp.json().get("numberRecordsProcessed"),
            }

        time.sleep(10)
