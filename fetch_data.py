"""
fetch_data.py - KEV Compliance Tracker: download CISA's KEV list and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests

# ---- Settings: the only part you change for your own data ----------------

URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
# If CISA blocks the request, this GitHub mirror has the same file:
# URL = "https://raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json"
PARAMS = {}
HEADERS = {"User-Agent": "CST1510-student-project"}   # some sites refuse requests with no name
RECORDS_KEY = "vulnerabilities"    # the key that holds the list of records

RENAME = {                         # ugly column name -> short column name
    "cveID": "cve_id",
    "vendorProject": "vendor",
    "vulnerabilityName": "name",
    "dateAdded": "date_added",
    "dueDate": "due_date",
    "knownRansomwareCampaignUse": "ransomware",
    "requiredAction": "required_action",
    "shortDescription": "description",
}
KEEP = ["cve_id", "vendor", "product", "name", "date_added", "due_date",
        "ransomware", "required_action", "description"]   # the columns you want
MUST_HAVE = ["cve_id", "vendor", "product", "due_date"]   # drop any row that is empty in these

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"


# ---- The functions -------------------------------------------------------

def get_data(url, params):
    """Ask for the data. Returns the JSON reply, or None if something went wrong."""
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=15)
        response.raise_for_status()          # turns 404, 500 ... into an error
        return response.json()
    except requests.RequestException as error:
        print("Could not get the data:", error)
        return None


def make_table(data, records_key):
    """Turn the JSON reply into a pandas table."""
    records = data[records_key] if records_key else data
    return pd.json_normalize(records, sep="_")


def tidy_data(df):
    """Rename, keep and clean the columns."""
    df = df.rename(columns=RENAME)

    # Extra cleaning for KEV:
    # 1. ransomware is "Known" or "Unknown" -> turn it into a simple Yes / No
    df["ransomware"] = df["ransomware"].map({"Known": "Yes"}).fillna("No")
    # 2. tidy the text columns (remove extra spaces)
    for column in ["vendor", "product", "name"]:
        df[column] = df[column].str.strip()

    df = df[KEEP]
    df = df.dropna(subset=MUST_HAVE)
    return df


def save_data(df, path):
    """Save the table as a CSV file."""
    path.parent.mkdir(exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} rows to {path}")


if __name__ == "__main__":
    data = get_data(URL, PARAMS)
    if data is not None:
        table = make_table(data, RECORDS_KEY)
        table = tidy_data(table)
        print(table.head())
        save_data(table, RAW_FILE)