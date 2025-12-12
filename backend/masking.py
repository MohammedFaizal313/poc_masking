# import pandas as pd
#
#
# def mask_email(email: str) -> str:
#     """Mask email: john@example.com -> j****@example.com"""
#     if not isinstance(email, str) or "@" not in email:
#         return email
#
#     name, domain = email.split("@", 1)
#     if len(name) <= 1:
#         masked_name = "*"
#     else:
#         masked_name = name[0] + "****"
#
#     return masked_name + "@" + domain
#
#
# def mask_phone(phone: str) -> str:
#     """Mask phone: 9876543210 -> ******3210"""
#     if not isinstance(phone, str):
#         return phone
#
#     phone = phone.strip()
#     if len(phone) <= 4:
#         return "****"
#
#     return "*" * (len(phone) - 4) + phone[-4:]
#
#
# def mask_csv_file(input_csv: str, output_csv: str):
#     """
#     Read a CSV → mask DMP_Email__c & DMP_Phone__c → save new masked CSV.
#     """
#     df = pd.read_csv(input_csv)
#
#     if "DMP_Email__c" in df.columns:
#         df["DMP_Email__c"] = df["DMP_Email__c"].apply(mask_email)
#
#     if "DMP_Phone__c" in df.columns:
#         df["DMP_Phone__c"] = df["DMP_Phone__c"].apply(mask_phone)
#
#     df.to_csv(output_csv, index=False)
#
#     return output_csv
# import pandas as pd
#
#
# # --------------------------
# # MASK EMAIL
# # --------------------------
# def mask_email(email: str) -> str:
#     if not isinstance(email, str) or "@" not in email:
#         return email
#
#     name, domain = email.split("@", 1)
#
#     if len(name) <= 1:
#         masked_name = "*"
#     else:
#         masked_name = name[0] + "****"  # j****@gmail.com
#
#     return masked_name + "@" + domain
#
#
# # --------------------------
# # MASK PHONE
# # --------------------------
# def mask_phone(phone: str) -> str:
#     if not isinstance(phone, str):
#         return phone
#
#     phone = phone.strip()
#
#     if len(phone) <= 4:
#         return "****"
#
#     return "*" * (len(phone) - 4) + phone[-4:]  # ******3210
#
#
# # --------------------------
# # MASK ACCOUNT NAME
# # --------------------------
# def mask_name(name: str) -> str:
#     """Example: Acme Corp -> A*** Corp"""
#     if not isinstance(name, str):
#         return name
#
#     name = name.strip()
#
#     if len(name) <= 1:
#         return "*"
#
#     # Keep the first letter, mask rest until a space
#     parts = name.split(" ", 1)
#
#     first = parts[0]
#     rest = parts[1] if len(parts) > 1 else ""
#
#     masked_first = first[0] + "***"  # A***
#
#     if rest:
#         return masked_first + " " + rest
#     else:
#         return masked_first
#
#
# # --------------------------
# # MASK CSV FILE
# # --------------------------
# def mask_csv_file(input_csv: str, output_csv: str, for_account=False):
#     """
#     Read a CSV, apply proper masking rules, save new masked CSV.
#     - for_account=False  → mask email + phone
#     - for_account=True   → mask Name only
#     """
#     df = pd.read_csv(input_csv)
#
#     if not for_account:
#         # CONTACT masking
#         if "DMP_Email__c" in df.columns:
#             df["DMP_Email__c"] = df["DMP_Email__c"].apply(mask_email)
#
#         if "DMP_Phone__c" in df.columns:
#             df["DMP_Phone__c"] = df["DMP_Phone__c"].apply(mask_phone)
#     else:
#         # ACCOUNT masking
#         if "Name" in df.columns:
#             df["Name"] = df["Name"].apply(mask_name)
#
#     df.to_csv(output_csv, index=False)
#     return output_csv
import pandas as pd

# ---------------------------------------------------
# EMAIL MASKING
# ---------------------------------------------------
def mask_email(email: str) -> str:
    if not isinstance(email, str) or "@" not in email:
        return email
    name, domain = email.split("@", 1)
    masked_name = name[0] + "****" if len(name) > 1 else "*"
    return masked_name + "@" + domain


# ---------------------------------------------------
# PHONE MASKING
# ---------------------------------------------------
def mask_phone(phone: str) -> str:
    if not isinstance(phone, str):
        return phone
    phone = phone.strip()
    if len(phone) <= 4:
        return "****"
    return "*" * (len(phone) - 4) + phone[-4:]


# ---------------------------------------------------
# ACCOUNT NAME MASKING
# ---------------------------------------------------
def mask_name(name: str) -> str:
    if not isinstance(name, str):
        return name

    name = name.strip()

    if len(name) <= 1:
        return "*"

    parts = name.split(" ", 1)
    first = parts[0]
    rest = parts[1] if len(parts) > 1 else ""
    masked_first = first[0] + "***"

    return masked_first + (" " + rest if rest else "")


# ---------------------------------------------------
# MAIN MASKING FUNCTION
# ---------------------------------------------------
def mask_csv_file(input_csv: str, output_csv: str, for_account=False):
    """
    Read a CSV → apply email/phone masking (contacts)
    OR apply name masking (accounts)
    Then save masked CSV.
    """
    # Load CSV
    df = pd.read_csv(input_csv)

    # DEBUG PRINT — THIS IS WHAT WE NEED
    print("📌 CSV LOADED:", input_csv)
    print("📌 CSV COLUMNS →", list(df.columns))
    print("--------------------------------------------------")

    # CONTACT MASKING
    if not for_account:
        # auto-detect email columns
        email_cols = [c for c in df.columns if "email" in c.lower()]
        phone_cols = [c for c in df.columns if "phone" in c.lower() or "mobile" in c.lower()]

        print("📌 DETECTED EMAIL COLUMNS →", email_cols)
        print("📌 DETECTED PHONE COLUMNS →", phone_cols)

        for col in email_cols:
            df[col] = df[col].astype(str).apply(mask_email)

        for col in phone_cols:
            df[col] = df[col].astype(str).apply(mask_phone)

    # ACCOUNT MASKING
    else:
        name_cols = [c for c in df.columns if "name" in c.lower()]

        print("📌 DETECTED NAME COLUMNS →", name_cols)

        for col in name_cols:
            df[col] = df[col].astype(str).apply(mask_name)

    # Save output
    df.to_csv(output_csv, index=False)
    print(f"✅ MASKED CSV SAVED → {output_csv}")

    return output_csv
