# KEV Compliance Tracker

A Streamlit web app that helps a company's security team check whether the vulnerabilities attackers are actively exploiting are fixed on its own systems before the deadline.
It matches the company's assets against CISA's Known Exploited Vulnerabilities (KEV) list, creates a remediation task with a deadline for each match, and reports a compliance percentage.

**Live app:** https://cst1510cw2-kev-compliance-tracker.streamlit.app/

## Data source

**CISA Known Exploited Vulnerabilities (KEV) catalog** - https://www.cisa.gov/known-exploited-vulnerabilities-catalog

KEV is the official list of vulnerabilities that are known to be exploited in real attacks. Each entry has a vendor, a product and a due date for fixing it, which makes it a good fit for tracking deadlines and compliance. It is free, needs no API key, and is updated whenever CISA adds a new vulnerability.

## Features

| Page | What it does |
|---|---|
| Home | Register and log in. Every other page needs a login. |
| Dashboard | Compliance percentage, overdue and open tasks, charts, tasks due in the next 7 days and the most overdue tasks. |
| Assets | Add company systems (vendor and product are picked from the KEV list). Admins can change criticality or delete assets. |
| Remediation | Scan assets against KEV, update task status, filter tasks and download a CSV compliance report. Closing a task needs written evidence. |
| KEV Explorer | Search and filter the full KEV list, including only vendors the company uses or only ransomware-linked entries. |
| Ask AI | Ask questions in plain English about the remediation tasks. |
| Audit Log | Who did what and when (admins only). |

### How deadlines and compliance work

- Each asset has a criticality with a fix window: Critical 7 days, High 14, Medium 30, Low 60.
- A task's deadline is whichever comes first: the fix window (counted from the day CISA added the vulnerability) or CISA's own due date.
- Task status: OPEN, IN PROGRESS, OVERDUE, COMPLIANT (fixed on time), LATE (fixed after the deadline) or RISK ACCEPTED.
- Compliance % = tasks that are not OVERDUE or LATE, divided by all tasks.

### Roles

| Action | Analyst | Admin |
|---|---|---|
| Add assets, scan, update tasks | Yes | Yes |
| Change criticality, delete assets | No | Yes |
| Accept risk on a task | No | Yes |
| View the audit log | No | Yes |

## Install and run

You need Python 3.10 or newer.

```
python -m pip install -r requirements.txt
python fetch_data.py        # download the KEV list and save DATA/raw.csv
python load_data.py         # create the database, sample assets and tasks
streamlit run main.py       # start the app
```

If `DATA/app.db` does not exist, the app also builds the database itself the first time it starts.

**Make an admin (on your own computer):** register in the app, then run `python make_admin.py` and type the username. Log out and back in.

**Secrets:** copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill it in. `AI_API_KEY` is needed for the Ask AI page. `ADMIN_USERNAME` and `ADMIN_PASSWORD` are only used online, where the app creates that admin account on first run. Never upload `secrets.toml`.

## Tests

```
python -m pytest tests -v
```

15 tests, none of which need the internet or an API key. Each test uses its own temporary database. They cover register and login, password hashing, a blocked SQL injection attempt, asset validation, deadline calculation, task status on and after the deadline, the evidence rule, the compliance percentage (including no tasks), and mocked AI and download calls.

## Project structure

| File | Job |
|---|---|
| `fetch_data.py` | downloads the KEV list, cleans it and saves `DATA/raw.csv` |
| `load_data.py` | builds the database from `raw.csv` (also used by the app on first run) |
| `make_admin.py` | gives a user the admin role |
| `main.py` | home page: register, log in, log out |
| `pages/` | Dashboard, Assets, Remediation, KEV Explorer, Ask AI, Audit Log |
| `app_model/db.py` | connects to the SQLite database |
| `app_model/schema.py` | creates the users, assets, tasks and audit_log tables |
| `app_model/users.py` | password hashing (bcrypt), register and login |
| `app_model/session.py` | remembers who is logged in and their role |
| `app_model/records.py` | reads and searches the KEV data |
| `app_model/assets.py` | `Asset` class and asset create, read, update, delete |
| `app_model/tasks.py` | `RemediationTask` class, matching assets to KEV, deadlines |
| `app_model/compliance.py` | `ComplianceTracker` class: compliance numbers for the dashboard |
| `app_model/audit.py` | the audit log |
| `app_model/ai.py` | sends a summary of the tasks to the AI and returns the answer |
| `tests/test_project.py` | automatic tests |
| `cheatsheets/` | Week 8-12 revision cheatsheets |

## Credits

- Vulnerability data: CISA Known Exploited Vulnerabilities catalog.
- Built with Streamlit, pandas, SQLite, bcrypt and the OpenAI Python library (using Groq).
- Built for CST1510 Coursework 2, Middlesex University Dubai, by Muhammed Jazeel.