# import os
# from concurrent.futures import ThreadPoolExecutor, as_completed
# from .salesforce import get_queryable_objects, get_object_fields
# from .salesforce_bulk_query import bulk_query_to_csv


# MAX_WORKERS = 5   # Safe default for Salesforce


# def generate_id_partitions(prefix: str, parts: int = 10):
#     """
#     Generate lexicographical Id ranges
#     """
#     step = int("F" * 15, 16) // parts
#     ranges = []

#     start = 0
#     for i in range(parts):
#         end = start + step
#         ranges.append((
#             f"{prefix}{start:015X}",
#             f"{prefix}{end:015X}"
#         ))
#         start = end

#     return ranges


# def run_bulk_extraction(base_output_dir="output"):
#     objects = get_queryable_objects()

#     os.makedirs(base_output_dir, exist_ok=True)

#     with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
#         futures = []

#         for obj in objects:
#             fields = get_object_fields(obj)
#             field_list = ", ".join(fields)

#             # Guess Id prefix (custom vs standard)
#             prefix = "a0" if obj.endswith("__c") else ""

#             partitions = generate_id_partitions(prefix, parts=5)

#             for idx, (start_id, end_id) in enumerate(partitions):
#                 soql = f"""
#                     SELECT {field_list}
#                     FROM {obj}
#                     WHERE Id >= '{start_id}' AND Id < '{end_id}'
#                 """

#                 output_path = f"{base_output_dir}/{obj}/part_{idx}.csv"

#                 futures.append(
#                     executor.submit(
#                         bulk_query_to_csv,
#                         soql=soql,
#                         output_csv=output_path
#                     )
#                 )

#         for future in as_completed(futures):
#             result = future.result()
#             print("Completed:", result)
