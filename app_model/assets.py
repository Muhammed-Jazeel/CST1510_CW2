"""
assets.py - KEV Compliance Tracker: the company's systems (assets).

The Asset class holds one system and checks it is valid.
The functions below save and load assets in the 'assets' table.
"""

import sqlite3

import pandas as pd

CRITICALITY_LEVELS = ["Critical", "High", "Medium", "Low"]
SLA_DAYS = {"Critical": 7, "High": 14, "Medium": 30, "Low": 60}   # days allowed to fix a KEV


class Asset:
    """One company system, for example the Dubai HQ firewall."""

    def __init__(self, name, vendor, product, owner="", criticality="Medium", asset_id=None):
        self.asset_id = asset_id
        self.name = name.strip()
        self.vendor = vendor.strip()
        self.product = product.strip()
        self.owner = owner.strip()
        self.criticality = criticality

    def validate(self):
        """Check the asset before saving it. Returns (True or False, message)."""
        if self.name == "" or self.vendor == "" or self.product == "":
            return False, "Name, vendor and product are required."
        if self.criticality not in CRITICALITY_LEVELS:
            return False, f"Criticality must be one of {CRITICALITY_LEVELS}."
        return True, "OK"

    def sla_days(self):
        """How many days the company allows to fix a KEV on this asset."""
        return SLA_DAYS[self.criticality]


# ---- SQL: create, read, update, delete -------------------------------------

def add_asset(conn, asset):
    """INSERT one Asset. Returns (True or False, message)."""
    ok, message = asset.validate()
    if not ok:
        return False, message
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO assets (name, vendor, product, owner, criticality) VALUES (?, ?, ?, ?, ?)",
            (asset.name, asset.vendor, asset.product, asset.owner, asset.criticality),
        )
        conn.commit()
    except sqlite3.IntegrityError:          # the UNIQUE rule on name
        return False, "An asset with that name already exists."
    return True, f"Added {asset.name}."


def get_all_assets(conn):
    """Every asset, as a table."""
    return pd.read_sql("SELECT * FROM assets ORDER BY id", conn)


def get_asset(conn, asset_id):
    """One asset as an Asset object, or None."""
    cur = conn.cursor()
    cur.execute("SELECT id, name, vendor, product, owner, criticality FROM assets WHERE id = ?", (asset_id,))
    row = cur.fetchone()
    if row is None:
        return None
    return Asset(row[1], row[2], row[3], row[4] or "", row[5], asset_id=row[0])


def update_criticality(conn, asset_id, criticality):
    """UPDATE one asset's criticality. Returns how many rows changed."""
    if criticality not in CRITICALITY_LEVELS:
        return 0
    cur = conn.cursor()
    cur.execute("UPDATE assets SET criticality = ? WHERE id = ?", (criticality, asset_id))
    conn.commit()
    return cur.rowcount


def delete_asset(conn, asset_id):
    """DELETE one asset and its tasks. Returns how many assets were deleted."""
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE asset_id = ?", (asset_id,))
    cur.execute("DELETE FROM assets WHERE id = ?", (asset_id,))
    conn.commit()
    return cur.rowcount


# ---- sample data, so the app has something to show ------------------------

SAMPLE_ASSETS = [
    Asset("Dubai HQ firewall", "Fortinet", "FortiOS", "Network team", "Critical"),
    Asset("Staff laptops", "Microsoft", "Windows", "IT support", "High"),
    Asset("Core router", "Cisco", "IOS XE", "Network team", "Critical"),
    Asset("Remote access VPN", "Ivanti", "Connect Secure", "Security team", "High"),
    Asset("Company website", "Apache", "HTTP Server", "Web team", "Medium"),
    Asset("File transfer server", "Progress", "MOVEit Transfer", "IT support", "Low"),
]


def add_sample_assets(conn):
    """Add the sample assets, but only if the table is empty. Returns how many were added."""
    if len(get_all_assets(conn)) > 0:
        return 0
    for asset in SAMPLE_ASSETS:
        add_asset(conn, asset)
    return len(SAMPLE_ASSETS)