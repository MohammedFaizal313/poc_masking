import httpx
import os
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()

TOKEN_URL = "https://login.salesforce.com/services/oauth2/token"
API_VERSION = "v62.0"

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
USERNAME = os.getenv("SALESFORCE_USERNAME")
PASSWORD = os.getenv("SALESFORCE_PASSWORD")


@lru_cache(maxsize=1)
def get_salesforce_session():
    """
    Authenticate once and reuse token + instance_url
    Thread-safe via LRU cache
    
    First call → Login → Token created → Cached
    Next 1M calls → Reuse cached token
    
    
    Multiple threads calling the function: 
    Only one executes the function
    Others wait and receive the cached result
    
    adv:

    No repeated auth calls
    No token churn
    No unnecessary network traffic
    
    """
    payload = {
        "grant_type": "password",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "username": USERNAME,
        "password": PASSWORD
    }

    resp = httpx.post(TOKEN_URL, data=payload)
    resp.raise_for_status()

    data = resp.json()
    return {
        "access_token": data["access_token"],
        "instance_url": data["instance_url"]
    }


def get_headers():
    session = get_salesforce_session()
    return {
        "Authorization": f"Bearer {session['access_token']}"
    }


def get_queryable_objects():
    """
    Fetch all queryable & retrievable objects
    """
    session = get_salesforce_session()
    url = f"{session['instance_url']}/services/data/{API_VERSION}/sobjects"

    resp = httpx.get(url, headers=get_headers())
    resp.raise_for_status()

    objects = []
    for obj in resp.json()["sobjects"]:
        if (
            obj.get("queryable")
            and obj.get("retrieveable")
            and not obj.get("deprecatedAndHidden")
        ):
            objects.append(obj["name"])

    return objects


def get_object_fields(object_name: str):
    """
    Fetch field list for SOQL generation
    """
    session = get_salesforce_session()
    url = f"{session['instance_url']}/services/data/{API_VERSION}/sobjects/{object_name}/describe"

    resp = httpx.get(url, headers=get_headers())
    resp.raise_for_status()

    fields = []
    for field in resp.json()["fields"]:
        if not field.get("calculated") and not field.get("encrypted"):
            fields.append(field["name"])

    return fields

