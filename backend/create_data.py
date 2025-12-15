import random
import csv
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker()

# Constants
TOTAL_RECORDS = 1_000_000
BATCH_SIZE = 100_000  # Process in batches to manage memory
OWNER_ID = "005bn00000CYsFBAA1"  # Constant Owner ID

# Static lists for picklist values
GENDERS = ["Male", "Female", "Nonbinary", "Not Listed"]
PRONOUNS = ["He/Him", "She/Her", "They/Them", "He/They", "She/They", "Not Listed"]
LANGUAGES = ["English", "Spanish", "French", "German", "Chinese", "Japanese", "Hindi", "Arabic"]
LEAD_SOURCES = ["Web", "Phone Inquiry", "Partner Referral", "Purchased List", "Other"]
LEVELS = ["Primary", "Secondary", "Tertiary"]
DEPARTMENTS = ["Sales", "Marketing", "Engineering", "HR", "Finance", "Operations", "Customer Service", "IT"]


def generate_salesforce_id(prefix="a8X"):
    """Generate a fake Salesforce 18-character ID"""
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    length = 18 - len(prefix)
    return prefix + ''.join(random.choices(chars, k=length))


def generate_phone():
    """Generate a 10-digit phone number"""
    return ''.join(str(random.randint(0, 9)) for _ in range(10))


def generate_random_date(start_year=2020, end_year=2025):
    """Generate a random datetime"""
    start_date = datetime(start_year, 1, 1)
    end_date = datetime(end_year, 12, 31)
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randint(0, days_between)
    random_date = start_date + timedelta(days=random_days)
    return random_date.strftime("%Y-%m-%dT%H:%M:%S.000+0000")


def generate_birthdate():
    """Generate a birthdate between 1950 and 2010"""
    start_date = datetime(1950, 1, 1)
    end_date = datetime(2010, 12, 31)
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randint(0, days_between)
    random_date = start_date + timedelta(days=random_days)
    return random_date.strftime("%Y-%m-%d")


def generate_contact_record(index):
    """Generate a single contact record as a dictionary"""
    contact_id = generate_salesforce_id("a8Xbn")
    account_id = ""

    created_date = generate_random_date(2020, 2025)
    last_modified_date = created_date

    gender = random.choice(GENDERS)
    pronoun = random.choice(PRONOUNS)

    # Generate consistent pronoun based on gender (80% of the time)
    if random.random() < 0.8:
        if gender == "Male":
            pronoun = "He/Him"
        elif gender == "Female":
            pronoun = "She/Her"
        elif gender == "Nonbinary":
            pronoun = "They/Them"

    first_name = fake.first_name()
    last_name = fake.last_name()
    full_name = f"{first_name} {last_name}"

    email = f"{first_name.lower()}.{last_name.lower()}@{fake.domain_name()}"

    # Mailing Address
    mailing_street = fake.street_address()
    mailing_city = fake.city()
    mailing_state_code = fake.state_abbr()
    mailing_postal = fake.postcode()
    mailing_country_code = "US"

    # Other Address (70% chance of having one)
    has_other_address = random.random() > 0.3
    other_street = fake.street_address() if has_other_address else ""
    other_city = fake.city() if has_other_address else ""
    other_state_code = fake.state_abbr() if has_other_address else ""
    other_postal = fake.postcode() if has_other_address else ""
    other_country_code = "US" if has_other_address else ""

    record = {
        "Id": contact_id,
        "OwnerId": OWNER_ID,
        "IsDeleted": "FALSE",
        "Name": full_name,
        "CurrencyIsoCode": "USD",
        "CreatedDate": created_date,
        "CreatedById": OWNER_ID,
        "LastModifiedDate": last_modified_date,
        "LastModifiedById": OWNER_ID,
        "SystemModstamp": last_modified_date,
        "MayEdit": "TRUE",
        "IsLocked": "FALSE",
        "LastViewedDate": generate_random_date(2024, 2025),
        "LastReferencedDate": generate_random_date(2024, 2025),
        "DMP_AssistantName__c": fake.name() if random.random() > 0.5 else "",
        "DMP_AssistantPhone__c": generate_phone() if random.random() > 0.5 else "",
        "DMP_Birthdate__c": generate_birthdate() if random.random() > 0.2 else "",
        "DMP_Contact_Owner__c": "",
        "DMP_Department__c": random.choice(DEPARTMENTS) if random.random() > 0.3 else "",
        "DMP_Description__c": (
            fake.text(max_nb_chars=200)
            .replace('\n', ' ')
            .replace('\r', ' ')
            if random.random() > 0.5
            else ""
        ),
        "DMP_Do_Not_Call__c": "TRUE" if random.choice([True, False]) else "FALSE",
        "DMP_Email__c": email,
        "DMP_Email_Opt_Out__c": "TRUE" if random.choice([True, False]) else "FALSE",
        "DMP_Fax__c": generate_phone() if random.random() > 0.7 else "",
        "DMP_Fax_Opt_Out__c": "TRUE" if random.choice([True, False]) else "FALSE",
        "DMP_Gender_Identity__c": gender if random.random() > 0.1 else "",
        "DMP_Home_Phone__c": generate_phone() if random.random() > 0.4 else "",
        "DMP_IndividualId__c": "",
        "DMP_Languages__c": random.choice(LANGUAGES) if random.random() > 0.2 else "",
        "DMP_Last_stay_in_touch_request_date__c": (
            generate_random_date(2024, 2025) if random.random() > 0.5 else ""
        ),
        "DMP_Last_stay_in_touch_save_date__c": (
            generate_random_date(2024, 2025) if random.random() > 0.5 else ""
        ),
        "DMP_Lead_source__c": random.choice(LEAD_SOURCES),
        "DMP_Level__c": random.choice(LEVELS),
        "DMP_Mailing_Address__Street__s": mailing_street,
        "DMP_Mailing_Address__City__s": mailing_city,
        "DMP_Mailing_Address__PostalCode__s": mailing_postal,
        "DMP_Mailing_Address__StateCode__s": mailing_state_code,
        "DMP_Mailing_Address__CountryCode__s": mailing_country_code,
        "DMP_Mailing_Address__Latitude__s": "",
        "DMP_Mailing_Address__Longitude__s": "",
        "DMP_Mailing_Address__GeocodeAccuracy__s": "",
        "DMP_Mobile__c": generate_phone(),
        "DMP_Other_Address__Street__s": other_street,
        "DMP_Other_Address__City__s": other_city,
        "DMP_Other_Address__PostalCode__s": other_postal,
        "DMP_Other_Address__StateCode__s": other_state_code,
        "DMP_Other_Address__CountryCode__s": other_country_code,
        "DMP_Other_Address__Latitude__s": "",
        "DMP_Other_Address__Longitude__s": "",
        "DMP_Other_Address__GeocodeAccuracy__s": "",
        "DMP_Other_phone__c": generate_phone() if random.random() > 0.6 else "",
        "DMP_Phone__c": generate_phone(),
        "DMP_Pronouns__c": pronoun if random.random() > 0.1 else "",
        "DMP_Title__c": fake.job() if random.random() > 0.3 else "",
        "DMP_AccountID__c": account_id,
    }

    return record


def generate_contacts_csv(total_records, batch_size, output_file):
    """Generate contacts in batches and write to CSV file"""
    print(f"Starting generation of {total_records:,} contact records...")
    print(f"Using constant OwnerId: {OWNER_ID}")
    print(f"Output format: CSV")
    print()

    # Define CSV headers
    headers = [
        "Id", "OwnerId", "IsDeleted", "Name", "CurrencyIsoCode",
        "CreatedDate", "CreatedById", "LastModifiedDate", "LastModifiedById",
        "SystemModstamp", "MayEdit", "IsLocked", "LastViewedDate",
        "LastReferencedDate", "DMP_AssistantName__c", "DMP_AssistantPhone__c",
        "DMP_Birthdate__c", "DMP_Contact_Owner__c", "DMP_Department__c",
        "DMP_Description__c", "DMP_Do_Not_Call__c", "DMP_Email__c",
        "DMP_Email_Opt_Out__c", "DMP_Fax__c", "DMP_Fax_Opt_Out__c",
        "DMP_Gender_Identity__c", "DMP_Home_Phone__c", "DMP_IndividualId__c",
        "DMP_Languages__c", "DMP_Last_stay_in_touch_request_date__c",
        "DMP_Last_stay_in_touch_save_date__c", "DMP_Lead_source__c",
        "DMP_Level__c", "DMP_Mailing_Address__Street__s",
        "DMP_Mailing_Address__City__s", "DMP_Mailing_Address__PostalCode__s",
        "DMP_Mailing_Address__StateCode__s", "DMP_Mailing_Address__CountryCode__s",
        "DMP_Mailing_Address__Latitude__s", "DMP_Mailing_Address__Longitude__s",
        "DMP_Mailing_Address__GeocodeAccuracy__s", "DMP_Mobile__c",
        "DMP_Other_Address__Street__s", "DMP_Other_Address__City__s",
        "DMP_Other_Address__PostalCode__s", "DMP_Other_Address__StateCode__s",
        "DMP_Other_Address__CountryCode__s", "DMP_Other_Address__Latitude__s",
        "DMP_Other_Address__Longitude__s", "DMP_Other_Address__GeocodeAccuracy__s",
        "DMP_Other_phone__c", "DMP_Phone__c", "DMP_Pronouns__c",
        "DMP_Title__c", "DMP_AccountID__c"
    ]

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()

        total_batches = (total_records + batch_size - 1) // batch_size

        for batch_num in range(0, total_records, batch_size):
            batch_end = min(batch_num + batch_size, total_records)
            print(f"Generating records {batch_num + 1:,} to {batch_end:,}...")

            batch_records = []
            for i in range(batch_num, batch_end):
                record = generate_contact_record(i)
                batch_records.append(record)

            writer.writerows(batch_records)

            print(f"Completed batch {batch_num // batch_size + 1} of {total_batches}")

    print(f"\nSuccessfully generated {total_records:,} records in {output_file}")


# Main execution
if __name__ == "__main__":
    output_filename = "dmp_contacts_1mill.csv"

    # Install required library first
    print("Make sure you have installed: pip install faker")
    print()

    generate_contacts_csv(TOTAL_RECORDS, BATCH_SIZE, output_filename)

    print("\nGeneration complete!")
    print(f"Output file: {output_filename}")