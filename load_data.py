"""
load_data.py - fill the database. Safe to run again.

Run it:  python load_data.py
The app also calls setup_database() itself the first time it runs (for example online).
"""

from pathlib import Path

from app_model.assets import add_sample_assets
from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_asset_table, create_audit_table, create_task_table, create_user_table
from app_model.tasks import create_tasks
from app_model.users import login_user, migrate_users_file, register_user, update_role

DATA_FOLDER = Path(__file__).parent / "DATA"


def setup_database(conn, admin_username=None, admin_password=None):
    """Create the tables and fill them. Returns (KEV rows, users moved, assets added, tasks created)."""
    create_user_table(conn)
    create_asset_table(conn)
    create_task_table(conn)
    create_audit_table(conn)

    loaded = 0
    csv_file = DATA_FOLDER / "raw.csv"
    if csv_file.exists():
        load_csv(conn, csv_file)
        loaded = count_records(conn)

    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    added = add_sample_assets(conn)
    new_tasks = create_tasks(conn) if loaded else 0

    # online: create the admin account from the secrets (never written in the code)
    if admin_username and admin_password:
        register_user(conn, admin_username, admin_password)
        if login_user(conn, admin_username, admin_password)[0]:     # only if the password really matches
            update_role(conn, admin_username, "admin")

    return loaded, moved, added, new_tasks


if __name__ == "__main__":
    conn = connect_database()
    loaded, moved, added, new_tasks = setup_database(conn)
    print(f"Loaded {loaded} KEV rows into the records table.")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    print(f"Added {added} sample asset(s).")
    print(f"Created {new_tasks} remediation task(s).")
    conn.close()