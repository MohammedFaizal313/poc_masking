import csv
import os
import re

# ---------------- Masking Functions ----------------

def mask_email(email: str) -> str:
    """Mask email keeping first letter and domain visible."""
    if not email or '@' not in email:
        return email
    name, domain = email.split('@')
    masked_name = name[0] + '*' * (len(name)-1) if len(name) > 1 else '*'
    return f"{masked_name}@{domain}"

def mask_phone(phone: str) -> str:
    """Mask phone number keeping last 4 digits visible."""
    if not phone:
        return phone
    digits = re.sub(r'\D', '', phone) 
    # it willl remove all the non numeric characters
    if len(digits) <= 4:
        return '0' * len(digits)
    return '0' * (len(digits)-4) + digits[-4:]

# ---------------- Threaded CSV Masking ----------------

def mask_rows(rows: list) -> list:
    """Mask email and phone for a list of rows."""
    for row in rows:
        if 'DMP_Email__c' in row:
            row['DMP_Email__c'] = mask_email(row['DMP_Email__c'])
        if 'DMP_Phone__c' in row:
            row['DMP_Phone__c'] = mask_phone(row['DMP_Phone__c'])
    return rows
'''
Prepare CSV for Bulk API Update
Salesforce rejects non-updateable/system fields
'''
def sanitize_update_csv(input_csv, output_csv, allowed_fields):
    """
    Remove non-updateable fields before Bulk API update
    
    Salesforce Bulk Update:

    Rejects extra columns
    Rejects read-only fields
    Fails entire job otherwise
    """
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)

    with open(input_csv, newline='', encoding='utf-8') as inp, \
         open(output_csv, "w", newline='', encoding='utf-8') as out:

        reader = csv.DictReader(inp)
        writer = csv.DictWriter(out, fieldnames=allowed_fields)
        writer.writeheader()

        for row in reader:
            writer.writerow({f: row.get(f) for f in allowed_fields})