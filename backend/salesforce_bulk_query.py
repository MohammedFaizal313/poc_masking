import requests
import time
import csv
import io
import os
from .salesforce import get_salesforce_session, get_headers, API_VERSION


def bulk_query_to_csv(soql: str, output_csv: str):
    """
    Fetch ALL records using Salesforce Bulk API 2.0 Query
    and stream results directly to CSV.
    """

    session = get_salesforce_session()
    instance_url = session["instance_url"]
    headers = get_headers()

    # ----------------------------------
    # 1️⃣ Create Bulk Query Job
    # ----------------------------------
    create_job_url = f"{instance_url}/services/data/{API_VERSION}/jobs/query"

    job_resp = requests.post(
        create_job_url,
        json={
            "operation": "query",
            "query": soql,
            "contentType": "CSV"
        },
        headers=headers
    )
    job_resp.raise_for_status()

    job_id = job_resp.json()["id"]

    # ----------------------------------
    # 2️⃣ Poll Job Status
    # ----------------------------------
    job_url = f"{create_job_url}/{job_id}"

    while True:
        status_resp = requests.get(job_url, headers=headers)
        status_resp.raise_for_status()

        state = status_resp.json()["state"]

        if state == "JobComplete":
            break
        if state in ("Failed", "Aborted"):
            raise RuntimeError(f"Bulk query failed: {status_resp.json()}")

        time.sleep(5)

    # ----------------------------------
    # 3️⃣ Stream Results to CSV
    # ----------------------------------
    results_url = f"{job_url}/results"
    locator = None
    total_records = 0

    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = None

        while True:
            params = {"maxRecords": 100000}
            if locator:
                params["locator"] = locator
                # Adds pagination cursor for next chunk

            resp = requests.get(results_url, headers=headers, params=params)
            resp.raise_for_status()

            reader = csv.DictReader(io.StringIO(resp.text))

            if writer is None:
                writer = csv.DictWriter(f, fieldnames=reader.fieldnames)
                writer.writeheader()

            rows = list(reader)
            writer.writerows(rows)
            total_records += len(rows)

            locator = resp.headers.get("Sforce-Locator")
            if not locator or locator == "null":
                break
            # pagination
            # Sforce-Locator is an HTTP response header it is added by salesforce
            # Sforce-Locator = tells you how to get the next chunk
    return {
        "job_id": job_id,
        "records_fetched": total_records,
        "output_file": output_csv
    }

