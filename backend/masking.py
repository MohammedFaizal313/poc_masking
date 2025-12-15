


import csv
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from .utils import mask_rows
import time

def mask_contact_csv_threaded(
    input_csv: str,
    output_csv: str,
    chunk_size: int = 100000,
    max_workers: int = 8
):
    """
    Thread-safe masking with guaranteed row order
    """

    start_time = time.time()
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    with open(input_csv, newline='', encoding='utf-8') as f_in:
        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames

        with open(output_csv, "w", newline='', encoding='utf-8') as f_out:
            writer = csv.DictWriter(f_out, fieldnames=fieldnames)
            writer.writeheader()

            futures = {}
            chunk = []
            chunk_index = 0

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                for row in reader:
                    chunk.append(row)
                    if len(chunk) >= chunk_size:
                        futures[chunk_index] = executor.submit(mask_rows, chunk.copy())
                        chunk.clear()
                        chunk_index += 1

                if chunk:
                    futures[chunk_index] = executor.submit(mask_rows, chunk.copy())

                for idx in sorted(futures.keys()):
                    writer.writerows(futures[idx].result())

    total_time = round(time.time() - start_time, 2)
    print(f"Masked CSV saved: {output_csv} | Time: {total_time}s")
    return total_time