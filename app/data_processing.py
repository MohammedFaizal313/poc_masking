import pandas as pd
import os

def save_to_csv(data: dict, filename: str) -> None:
    """Convert the Salesforce data to CSV format."""
    # Convert the JSON response to DataFrame
    records = data.get('records', [])
    if not records:
        raise ValueError("No records found in the data.")

    df = pd.DataFrame(records)

    # Define the path to save the CSV file
    output_dir = 'output'
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, filename)

    # Save DataFrame to CSV
    df.to_csv(output_path, index=False)
    print(f"Data saved to {output_path}")

#
# import pandas as pd
# import os
# from datetime import datetime
#
# def save_to_csv(data: dict, filename: str) -> None:
#     """Convert the Salesforce data to CSV format."""
#     # Ensure that 'records' key exists in the data
#     records = data.get('records', [])
#     if not records:
#         raise ValueError("No records found in the data.")
#
#     # Convert the JSON response to DataFrame
#     df = pd.DataFrame(records)
#
#     # Check if DataFrame is empty
#     if df.empty:
#         raise ValueError("No records to save after conversion to DataFrame.")
#
#     # Define the path to save the CSV file
#     output_dir = 'output'
#     os.makedirs(output_dir, exist_ok=True)
#
#     # Append timestamp to filename to avoid overwriting
#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     file_name = f"{timestamp}_{filename}"
#
#     output_path = os.path.join(output_dir, file_name)
#
#     # Save DataFrame to CSV
#     df.to_csv(output_path, index=False)
#     print(f"Data saved to {output_path}")
