import httpx
import os
from dotenv import load_dotenv
import time

# Load environment variables from .env
load_dotenv()

# Salesforce OAuth endpoint and API URL
TOKEN_URL = "https://login.salesforce.com/services/oauth2/token"
INSTANCE_URL = "https://re1724212738815.my.salesforce-setup.com"  # Replace this with your Salesforce instance URL
API_VERSION = "v62.0"  # Make sure this is the correct version for your Salesforce instance

# Salesforce credentials (ensure these are in your .env file)
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
SALESFORCE_USERNAME = os.getenv("SALESFORCE_USERNAME")
SALESFORCE_PASSWORD = os.getenv("SALESFORCE_PASSWORD")

def get_access_token() -> str:
    """Authenticate and fetch the Salesforce access token."""
    payload = {
        'grant_type': 'password',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'username': SALESFORCE_USERNAME,
        'password': SALESFORCE_PASSWORD
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}

    response = httpx.post(TOKEN_URL, data=payload, headers=headers)

    if response.status_code == 200:
        access_token = response.json().get("access_token")
        return access_token
    else:
        raise Exception(f"Error getting access token: {response.text}")


def query_salesforce_data(query: str, access_token: str) -> dict:
    """Fetch data from Salesforce using the provided SOQL query."""
    headers = {
        'Authorization': f'Bearer {access_token}'
    }

    # List to hold all records
    all_records = []

    # The initial query request
    response = httpx.get(f"{INSTANCE_URL}/services/data/{API_VERSION}/query", params={'q': query}, headers=headers)

    if response.status_code == 200:
        data = response.json()
        all_records.extend(data.get('records', []))

        # Handle pagination: if there are more records, keep fetching
        while 'nextRecordsUrl' in data:
            next_url = data['nextRecordsUrl']
            response = httpx.get(f"{INSTANCE_URL}{next_url}", headers=headers)
            if response.status_code == 200:
                data = response.json()
                all_records.extend(data.get('records', []))
            else:
                raise Exception(f"Error fetching next page: {response.text}")

        return {'records': all_records}
    else:
        raise Exception(f"Error querying Salesforce: {response.text}")




# def create_bulk_job(query: str, access_token: str) -> str:
#     """Create a Bulk API job."""
#     headers = {
#         'Authorization': f'Bearer {access_token}',
#         'Content-Type': 'application/json'
#     }
#
#     job_data = {
#         "operation": "query",  # Query operation
#         "object": "DMP_Contact__c",  # Object type to query, e.g., DMP_Contact__c
#         "query": query,  # SOQL Query
#         "contentType": "CSV",  # CSV file format
#         "lineEnding": "LF",  # Line endings (LF = Line Feed)
#         "batchSize": 10000  # Batch size (usually 10,000 records per batch)
#     }
#
#     response = httpx.post(f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query",
#                           headers=headers, json=job_data)
#
#     if response.status_code == 201:
#         job_info = response.json()
#         return job_info["id"]
#     else:
#         raise Exception(f"Error creating Bulk API job: {response.text}")


# def create_bulk_job(query: str, access_token: str) -> str:
#     """Create a Bulk API job."""
#     headers = {
#         'Authorization': f'Bearer {access_token}',
#         'Content-Type': 'application/json'
#     }
#
#     job_data = {
#         "operation": "query",  # Query operation
#         "query": query,  # SOQL Query
#         "contentType": "CSV",  # CSV file format
#         "lineEnding": "LF"  # Line endings (LF = Line Feed)
#         # No need for the 'object' field, it's derived from the query
#     }
#
#     response = httpx.post(f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query",
#                           headers=headers, json=job_data)
#
#     if response.status_code == 201:
#         job_info = response.json()
#         return job_info["id"]
#     else:
#         raise Exception(f"Error creating Bulk API job: {response.text}")
#
# def check_job_status(job_id: str, access_token: str) -> str:
#     """Check the status of the Bulk API job."""
#     headers = {
#         'Authorization': f'Bearer {access_token}'
#     }
#     response = httpx.get(f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query/{job_id}", headers=headers)
#
#     if response.status_code == 200:
#         job_status = response.json()
#         return job_status["state"]  # 'Queued', 'InProgress', or 'JobComplete'
#     else:
#         raise Exception(f"Error checking job status: {response.text}")
#
# def wait_for_job_completion(job_id: str, access_token: str) -> None:
#     """Wait until the Bulk API job completes."""
#     while True:
#         status = check_job_status(job_id, access_token)
#         if status == "JobComplete":
#             print("Job is complete.")
#             break
#         elif status == "Failed":
#             raise Exception("Job failed.")
#         else:
#             print("Waiting for job to complete... Status:", status)
#             time.sleep(30)  # Check every 30 seconds
#
# def get_job_results(job_id: str, access_token: str) -> list:
#     """Retrieve the results of the completed Bulk API job."""
#     headers = {
#         'Authorization': f'Bearer {access_token}'
#     }
#     result_url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query/{job_id}/results"
#     response = httpx.get(result_url, headers=headers)
#
#     if response.status_code == 200:
#         results = response.json()
#         return results  # This should be the CSV data, which you can save to a file
#     else:
#         raise Exception(f"Error fetching job results: {response.text}")
#
# # def check_job_status(job_id: str, access_token: str) -> str:
# #     """Check the status of the Bulk API job."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #     response = httpx.get(f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query/{job_id}", headers=headers)
# #
# #     if response.status_code == 200:
# #         job_status = response.json()
# #         return job_status["state"]  # 'Queued', 'InProgress', or 'JobComplete'
# #     else:
# #         raise Exception(f"Error checking job status: {response.text}")
# #
# # def wait_for_job_completion(job_id: str, access_token: str) -> None:
# #     """Wait until the Bulk API job completes."""
# #     while True:
# #         status = check_job_status(job_id, access_token)
# #         if status == "JobComplete":
# #             print("Job is complete.")
# #             break
# #         elif status == "Failed":
# #             raise Exception("Job failed.")
# #         else:
# #             print("Waiting for job to complete...")
# #             time.sleep(30)  # Check every 30 seconds
# #
# # def get_job_results(job_id: str, access_token: str) -> list:
# #     """Retrieve the results of the completed Bulk API job."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #     result_url = f"{INSTANCE_URL}/services/data/{API_VERSION}/jobs/query/{job_id}/results"
# #     response = httpx.get(result_url, headers=headers)
# #
# #     if response.status_code == 200:
# #         results = response.json()
# #         return results  # This should be the CSV data, which you can save to a file
# #     else:
# #         raise Exception(f"Error fetching job results: {response.text}")
#

#
#
# # def fetch_all_objects(access_token: str) -> dict:
# #     """Fetch all objects available in Salesforce."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #
# #     # The endpoint for getting all objects in Salesforce
# #     url = f"{INSTANCE_URL}/services/data/{API_VERSION}/sobjects/"
# #
# #     all_objects = []
# #
# #     while url:
# #         response = httpx.get(url, headers=headers)
# #
# #         if response.status_code == 200:
# #             data = response.json()
# #             all_objects.extend(data.get('sobjects', []))
# #
# #             # Handle pagination: if there are more records, use nextRecordsUrl
# #             url = data.get('nextRecordsUrl')  # Salesforce provides pagination link
# #             if url:
# #                 url = f"{INSTANCE_URL}{url}"  # Prepend instance URL to the nextRecordsUrl
# #         else:
# #             raise Exception(f"Error fetching objects: {response.text}")
# #
# #     return {'objects': all_objects}
# #
# # def fetch_object_names(access_token: str) -> list:
# #     """Fetch only the object names available in Salesforce."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #
# #     # The endpoint for getting all objects in Salesforce
# #     url = f"{INSTANCE_URL}/services/data/{API_VERSION}/sobjects/"
# #
# #     object_names = []
# #
# #     while url:
# #         response = httpx.get(url, headers=headers)
# #
# #         if response.status_code == 200:
# #             data = response.json()
# #             # Extract only the 'name' field from each object in 'sobjects'
# #             object_names.extend([obj['name'] for obj in data.get('sobjects', [])])
# #
# #             # Handle pagination: if there are more records, use nextRecordsUrl
# #             url = data.get('nextRecordsUrl')  # Salesforce provides pagination link
# #             if url:
# #                 url = f"{INSTANCE_URL}{url}"  # Prepend instance URL to the nextRecordsUrl
# #         else:
# #             raise Exception(f"Error fetching objects: {response.text}")
# #
# #     return object_names
# #
# #
# # def fetch_custom_objects(access_token: str) -> list:
# #     """Fetch only the custom objects available in Salesforce."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #
# #     # The endpoint for getting all objects in Salesforce
# #     url = f"{INSTANCE_URL}/services/data/{API_VERSION}/sobjects/"
# #
# #     custom_object_names = []
# #
# #     while url:
# #         response = httpx.get(url, headers=headers)
# #
# #         if response.status_code == 200:
# #             data = response.json()
# #             # Filter only the custom objects by checking for the '__c' suffix in the name
# #             custom_object_names.extend([obj['name'] for obj in data.get('sobjects', []) if obj['name'].endswith('__c')])
# #
# #             # Handle pagination: if there are more records, use nextRecordsUrl
# #             url = data.get('nextRecordsUrl')  # Salesforce provides pagination link
# #             if url:
# #                 url = f"{INSTANCE_URL}{url}"  # Prepend instance URL to the nextRecordsUrl
# #         else:
# #             raise Exception(f"Error fetching objects: {response.text}")
# #
# #     return custom_object_names
# #
# # def fetch_object_fields(object_name: str, access_token: str) -> dict:
# #     """Fetch the fields of a specific Salesforce object."""
# #     headers = {
# #         'Authorization': f'Bearer {access_token}'
# #     }
# #
# #     # The endpoint to describe the object (to get its fields)
# #     url = f"{INSTANCE_URL}/services/data/{API_VERSION}/sobjects/{object_name}/describe"
# #
# #     response = httpx.get(url, headers=headers)
# #
# #     if response.status_code == 200:
# #         data = response.json()
# #         # Return the fields information from the describe response
# #         return data.get('fields', [])
# #     else:
# #         raise Exception(f"Error fetching object fields: {response.text}")
