from fastapi import FastAPI
from .salesforce import get_access_token, query_salesforce_data
from .salesforce_bulk import bulk_query
from .data_processing import save_to_csv
import time
from .masking import mask_csv_file
from .salesforce_bulk_update import bulk_update_from_csv


app = FastAPI()

@app.get("/push-masked-data")
async def push_masked_data():

    try:
        # CONTACT UPDATE
        contact_result = bulk_update_from_csv(
            "DMP_Contact__c",
            "output/DMP_Contact333_masked.csv"
        )

        # ACCOUNT UPDATE
        account_result = bulk_update_from_csv(
            "DMP_Account__c",
            "output/DMP_Account333_masked.csv"
        )

        return {
            "message": "Masked data pushed back to Salesforce!",
            "contact_update_status": contact_result,
            "account_update_status": account_result
        }

    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def root():
    return {"message": "Welcome to the API!"}

@app.get("/fetch-data-bulk-mask")
async def fetch_data_bulk():
    start_time = time.time()

    try:
        # -------------------------------
        # CONTACT BULK QUERY
        # -------------------------------
        soql_contact = """
            SELECT Id, Name, DMP_Email__c, DMP_Phone__c
            FROM DMP_Contact__c
        """
        contact_data = bulk_query(soql_contact, limit=2)

        raw_contact_csv = "DMP_Contact333.csv"
        save_to_csv({"records": contact_data}, raw_contact_csv)

        # Masking output
        masked_contact_csv = "DMP_Contact333_masked.csv"
        mask_csv_file(f"output/{raw_contact_csv}", f"output/{masked_contact_csv}")

        # -------------------------------
        # ACCOUNT BULK QUERY
        # -------------------------------
        soql_account = """
            SELECT Id, Name, DMP_Industry__c, DMP_Annual_Revenue__c, DMP_Account_Source__c
            FROM DMP_Account__c
        """
        account_data = bulk_query(soql_account, limit=2)

        raw_account_csv = "DMP_Account333.csv"
        save_to_csv({"records": account_data}, raw_account_csv)

        # Masking output
        masked_account_csv = "DMP_Account333_masked.csv"
        mask_csv_file(f"output/{raw_account_csv}", f"output/{masked_account_csv}")

        end_time = time.time()
        total_time = round(end_time - start_time, 2)

        return {
            "message": "Bulk API + Masking Completed!",
            "raw_files_saved": [
                raw_contact_csv,
                raw_account_csv
            ],
            "masked_files_saved": [
                masked_contact_csv,
                masked_account_csv
            ],
            "time_taken_seconds": total_time
        }

    except Exception as e:
        return {"error": str(e)}

@app.get("/fetch-data-bulk")
async def fetch_data_bulk():
    start_time = time.time()   # ⏱ Start timer

    try:
        # -------------------------------
        # Bulk Query for TOP 20 Contacts
        # -------------------------------
        soql_contact = """
            SELECT Id,DMP_Email__c, DMP_Phone__c
            FROM DMP_Contact__c
        """
        contact_data = bulk_query(soql_contact, limit=500000)
        save_to_csv({"records": contact_data}, "DMP_Contact333.csv")

        soql_account = """
            SELECT Id,DMP_Industry__c, DMP_Annual_Revenue__c
            FROM DMP_Account__c
        """
        account_data = bulk_query(soql_account, limit=500000)
        save_to_csv({"records": account_data}, "DMP_Account333.csv")

        end_time = time.time()
        total_time = round(end_time - start_time, 2)

        return {
            "message": "Bulk API data fetched successfully!",
            "time_taken_seconds": total_time
        }

    except Exception as e:
        return {"error": str(e)}

# @backend.get("/fetch-data-bulk")
# async def fetch_data_bulk():
#     try:
#         # -------------------------------
#         # Bulk Query for TOP 20 Contacts
#         # -------------------------------
#         soql_contact = """
#             SELECT Id, Name, DMP_Email__c, DMP_Phone__c
#             FROM DMP_Contact__c
#         """
#         contact_data = bulk_query(soql_contact, limit=20)
#         save_to_csv({"records": contact_data}, "DMP_Contact_20.csv")
#
#         # -------------------------------
#         # Bulk Query for TOP 20 Accounts
#         # -------------------------------
#         soql_account = """
#             SELECT Id, Name, DMP_Industry__c, DMP_Annual_Revenue__c
#             FROM DMP_Account__c
#         """
#         account_data = bulk_query(soql_account, limit=20)
#         save_to_csv({"records": account_data}, "DMP_Account_20.csv")
#
#         return {"message": "Bulk API data fetched successfully!"}
#
#     except Exception as e:
#         return {"error": str(e)}


@app.get("/fetch-data")
async def fetch_data():
    try:
        # Step 1: Get access token from Salesforce
        access_token = get_access_token()

        # Step 2: Query Salesforce for DMP_Contact__c records
        query_contact = "SELECT Id, Name, DMP_Email__c, DMP_Phone__c FROM DMP_Contact__c"
        contact_data = query_salesforce_data(query_contact, access_token)
        save_to_csv(contact_data, 'DMP_Contact.csv')

        # Step 3: Query Salesforce for DMP_Account__c records
        query_account = "SELECT Id, Name, DMP_Industry__c, DMP_Annual_Revenue__c FROM DMP_Account__c"
        account_data = query_salesforce_data(query_account, access_token)
        save_to_csv(account_data, 'DMP_Account.csv')

        return {"message": "Data fetching and CSV saving completed successfully!"}

    except Exception as e:
        # In case of errors, return the error message
        return {"error": str(e)}


# @backend.get("/bulk-fetch-data")
# async def fetch_data():
#     try:
#         # Step 1: Get access token from Salesforce
#         access_token = get_access_token()
#
#         # Step 2: Define SOQL Query for DMP_Contact__c
#         query = "SELECT Id, Name, DMP_Email__c, DMP_Phone__c FROM DMP_Contact__c"
#
#         # Step 3: Create Bulk Job
#         job_id = create_bulk_job(query, access_token)
#
#         # Step 4: Wait for the job to complete
#         wait_for_job_completion(job_id, access_token)
#
#         # Step 5: Retrieve the results of the job
#         contact_data = get_job_results(job_id, access_token)
#
#         # Step 6: Save results to CSV
#         save_to_csv(contact_data, 'DMP_Contact.csv')
#
#         return {"message": "Data fetching and CSV saving completed successfully!"}
#
#     except Exception as e:
#         return {"error": str(e)}

# @backend.get("/bulk-fetch-data")
# async def fetch_data():
#     try:
#         # Step 1: Get access token from Salesforce
#         access_token = get_access_token()
#
#         # Step 2: Query Salesforce for DMP_Contact__c and DMP_Account__c using Bulk API
#         query_contact = "SELECT Id, Name, DMP_Email__c, DMP_Phone__c FROM DMP_Contact__c"
#         query_account = "SELECT Id, Name, DMP_Industry__c, DMP_Annual_Revenue__c FROM DMP_Account__c"
#
#         # Create Bulk Jobs for each query
#         contact_job_id = create_bulk_job(query_contact, access_token)
#         account_job_id = create_bulk_job(query_account, access_token)
#
#         # Wait for both jobs to complete
#         wait_for_job_completion(contact_job_id, access_token)
#         wait_for_job_completion(account_job_id, access_token)
#
#         # Retrieve the results of the Bulk Jobs
#         contact_data = get_job_results(contact_job_id, access_token)
#         account_data = get_job_results(account_job_id, access_token)
#
#         # Save the results to CSV
#         save_to_csv(contact_data, 'DMP_Contact.csv')
#         save_to_csv(account_data, 'DMP_Account.csv')
#
#         return {"message": "Data fetching and CSV saving completed successfully!"}
#
#     except Exception as e:
#         # In case of errors, return the error message
#         return {"error": str(e)}

# @backend.get("/fetch-all-objects")
# async def fetch_all_objects_route():
#     """Fetch all objects available in Salesforce."""
#     try:
#         # Get access token
#         access_token = get_access_token()
#
#         # Fetch all objects
#         objects = fetch_all_objects(access_token)
#
#         return {"objects": objects}
#
#     except Exception as e:
#         return {"error": str(e)}
#
#
# @backend.get("/fetch-object-names")
# async def fetch_object_names_route():
#     """Fetch only the names of all objects available in Salesforce."""
#     try:
#         # Get access token
#         access_token = get_access_token()
#
#         # Fetch object names
#         object_names = fetch_object_names(access_token)
#
#         return {"object_names": object_names}
#
#     except Exception as e:
#         return {"error": str(e)}
#
# @backend.get("/fetch-custom-object-names")
# async def fetch_custom_object_names_route():
#     """Fetch only the names of custom objects available in Salesforce."""
#     try:
#         # Get access token
#         access_token = get_access_token()
#
#         # Fetch custom object names
#         custom_object_names = fetch_custom_objects(access_token)
#
#         return {"custom_object_names": custom_object_names}
#
#     except Exception as e:
#         return {"error": str(e)}
#
# @backend.get("/fetch-object-fields/{object_name}")
# async def fetch_object_fields_route(object_name: str):
#     """Fetch the fields of a specific Salesforce object."""
#     try:
#         # Get access token
#         access_token = get_access_token()
#
#         # Fetch fields for the specific object
#         fields = fetch_object_fields(object_name, access_token)
#
#         return {"object": object_name, "fields": fields}
#
#     except Exception as e:
#         return {"error": str(e)}
#
