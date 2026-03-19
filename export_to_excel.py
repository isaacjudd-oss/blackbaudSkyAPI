"""
Fetch data from Blackbaud SKY API and export to Excel.
Run: python export_to_excel.py
"""

import pandas as pd

from sky_client import get_constituents, get_gifts


def export_constituents(filename="constituents.xlsx"):
    print("Fetching constituents...")
    data = get_constituents()
    records = data.get("value", [])
    if not records:
        print("No constituent data returned.")
        return
    df = pd.json_normalize(records)
    df.to_excel(filename, index=False)
    print(f"Saved {len(df)} constituents to {filename}")


def export_gifts(filename="gifts.xlsx"):
    print("Fetching gifts...")
    data = get_gifts()
    records = data.get("value", [])
    if not records:
        print("No gift data returned.")
        return
    df = pd.json_normalize(records)
    df.to_excel(filename, index=False)
    print(f"Saved {len(df)} gifts to {filename}")


if __name__ == "__main__":
    export_constituents()
    export_gifts()
