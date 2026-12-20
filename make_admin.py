"""
make_admin.py - give a user the admin role. Only someone with access to this computer can run it.

Run it:  python make_admin.py
"""

from app_model.db import connect_database
from app_model.users import get_user, update_role

if __name__ == "__main__":
    name = input("Username to make admin: ").strip()
    conn = connect_database()
    if get_user(conn, name) is None:
        print("No user with that name.")
    else:
        update_role(conn, name, "admin")
        print(f"{name} is now an admin.")
    conn.close()
    