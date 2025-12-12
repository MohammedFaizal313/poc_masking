import httpx
import time
import pandas as pd
from .salesforce import get_access_token, INSTANCE_URL, API_VERSION


def bulk_update_from_csv(object_api_name: str, csv_path: str):
    """
    Bulk API 2.0 UPDATE job:
    - object_api_name = "DMP_Contact__c" or "DMP_Account__c"
    - csv_path = "output/DMP_Contact_masked.csv"
    """

    access_token = get_access_token()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # --------------------------------------------------------
    # 1. Create UPDATE job
    # --------------------------------------------------------
    create_job_url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/ingest"

    payload = {
        "object": object_api_name,
        "operation": "update",
        "contentType": "CSV",
        "lineEnding": "LF"
    }

    job_resp = httpx.post(create_job_url, json=payload, headers=headers)
    job = job_resp.json()

    if "id" not in job:
        raise Exception(f"Failed to create update job: {job}")

    job_id = job["id"]
    print(f"📌 Created update job: {job_id}")

    # --------------------------------------------------------
    # 2. Upload CSV file
    # --------------------------------------------------------
    upload_url = f"{create_job_url}/{job_id}/batches"

    df = pd.read_csv(csv_path)
    # csv_data = df.to_csv(index=False)
    csv_data = df.to_csv(index=False, lineterminator="\n")
    upload_resp = httpx.put(upload_url, content=csv_data, headers={
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "text/csv"
    })

    if upload_resp.status_code not in (200, 201):
        raise Exception(f"CSV upload failed: {upload_resp.text}")

    print("📌 CSV Uploaded to Job")

    # --------------------------------------------------------
    # 3. Close the job
    # --------------------------------------------------------
    close_url = f"{create_job_url}/{job_id}"

    close_resp = httpx.patch(close_url, json={"state": "UploadComplete"}, headers=headers)

    print("📌 Job marked as UploadComplete")

    # --------------------------------------------------------
    # 4. Wait until job completes
    # --------------------------------------------------------
    while True:
        status = httpx.get(close_url, headers=headers).json()
        state = status["state"]

        print(f"⏳ Job Status: {state}")

        if state in ("JobComplete", "Failed", "Aborted"):
            break

        time.sleep(3)

    print("📌 FINAL JOB STATUS:", state)

    return status
