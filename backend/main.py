
# @app.get("/push-masked-data")
# async def push_masked_data():
#
#     try:
#         # CONTACT UPDATE
#         contact_result = bulk_update_from_csv(
#             "DMP_Contact__c",
#             "output/DMP_Contact333_masked.csv"
#         )
#
#         # ACCOUNT UPDATE
#         account_result = bulk_update_from_csv(
#             "DMP_Account__c",
#             "output/DMP_Account333_masked.csv"
#         )
#
#         return {
#             "message": "Masked data pushed back to Salesforce!",
#             "contact_update_status": contact_result,
#             "account_update_status": account_result
#         }
#
#     except Exception as e:
#         return {"error": str(e)}
#

from backend.utils import sanitize_update_csv

from .salesforce_bulk_query import  bulk_query_to_csv
from fastapi import FastAPI
# from .bulk_orchestrator import run_bulk_extraction
from fastapi.responses import FileResponse
from .masking import mask_contact_csv_threaded
import time
from .salesforce_bulk_update import bulk_update_from_csv
app = FastAPI()


@app.get("/fetch-mask-push")
async def fetch_mask_push():
    overall_start = time.time()

    try:
        # ===============================
        # STEP 1: FETCH
        # ===============================
        fetch_start = time.time()

        fetch_result = bulk_query_to_csv(
            soql="""
                SELECT Id, DMP_Email__c, DMP_Phone__c
                FROM DMP_Contact__c
            """,
            output_csv="output/DMP_Contact__c_fetch.csv"
        )

        fetch_time = round(time.time() - fetch_start, 2)

        # ===============================
        # STEP 2: MASK
        # ===============================
        mask_start = time.time()

        mask_contact_csv_threaded(
            input_csv="output/DMP_Contact__c_fetch.csv",
            output_csv="output/DMP_Contact__c_masked.csv"
        )

        mask_time = round(time.time() - mask_start, 2)

        # ===============================
        # STEP 3: SANITIZE CSV
        # ===============================
        sanitize_update_csv(
            input_csv="output/DMP_Contact__c_masked.csv",
            output_csv="output/DMP_Contact__c_update.csv",
            allowed_fields=["Id", "DMP_Email__c", "DMP_Phone__c"]
        )

        # ===============================
        # STEP 4: PUSH BACK
        # ===============================
        push_start = time.time()

        push_result = bulk_update_from_csv(
            object_name="DMP_Contact__c",
            csv_file_path="output/DMP_Contact__c_update.csv"
        )

        push_time = round(time.time() - push_start, 2)

        return {
            "message": "Fetch → Mask → Push completed",
            "fetch": fetch_result,
            "timing": {
                "fetch": fetch_time,
                "mask": mask_time,
                "push": push_time,
                "total": round(time.time() - overall_start, 2)
            },
            "push_result": push_result
        }

    except Exception as e:
        return {"status": "failed", "error": str(e)}




@app.get("/fetch-data-bulk")
async def fetch_data_bulk():
    try:
        # -------------------------------
        # DMP CONTACT
        # -------------------------------
        contact_result = bulk_query_to_csv(
            soql="""
                SELECT Id, Name, DMP_Email__c, DMP_Phone__c
                FROM DMP_Contact__c
            """,
            output_csv="output/DMP_Contact__c_new.csv"
        )

        # -------------------------------
        # DMP ACCOUNT
        # -------------------------------
        account_result = bulk_query_to_csv(
            soql="""
                SELECT Id, Name, DMP_Industry__c, DMP_Annual_Revenue__c
                FROM DMP_Account__c
            """,
            output_csv="output/DMP_Account__c_new.csv"
        )

        return {
            "message": "Bulk fetch completed successfully",
            "contact": contact_result,
            "account": account_result
        }

    except Exception as e:
        return {"error": str(e)}


@app.get("/")
def root():
    return {"status": "running"}


@app.get("/mask-contact-threaded")
async def mask_contact_data_threaded():
    """
    Mask DMP_Contact__c CSV (Email + Phone) using multithreading
    and return the masked CSV as download.
    """
    input_file = "output/DMP_Contact__c_new.csv"
    output_file = "output/DMP_Contact__c_masked.csv"

    try:
        # Run threaded masking
        mask_contact_csv_threaded(
            input_csv=input_file,
            output_csv=output_file,
            chunk_size=100000,  # adjust based on memory
            max_workers=8       # adjust based on CPU cores
        )

        # Return the masked CSV for download
        return FileResponse(output_file, filename="DMP_Contact__c_masked.csv")

    except Exception as e:
        return {"error": str(e)}

