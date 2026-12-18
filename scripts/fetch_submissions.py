#!/usr/bin/env python3
"""fetch_submissions.py -- pull new rows from the "Submit Your Music" Google Form
responses sheet into data/submissions.json.

Uses a service account (not the interactive OAuth flow used for local/manual
checks), because this runs unattended in GitHub Actions. Needs the secret
GOOGLE_SHEETS_SERVICE_ACCOUNT_JSON (the full JSON key content, not a path) with
read access shared on the sheet. See docs/submissions-automation.md for the
one-time setup steps.
"""
import json
import os
import sys
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "data" / "submissions.json"

SHEET_ID = "1t_WyselEMFH0pBiTaeSvA5e5f8SI17CHIzhS9gA163A"
RANGE = "Form Responses 1!A2:K"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

# "based" and "audience" were added to the form on 2026-12-18 (columns J, K);
# older rows leave them blank.
FIELDS = ["timestamp", "email", "bio", "instagram", "spotify", "youtube", "language", "genre", "name", "based", "audience"]


def main():
    key_json = os.environ.get("GOOGLE_SHEETS_SERVICE_ACCOUNT_JSON")
    if not key_json:
        print("GOOGLE_SHEETS_SERVICE_ACCOUNT_JSON not set, skipping fetch.")
        sys.exit(0)

    info = json.loads(key_json)
    creds = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    svc = build("sheets", "v4", credentials=creds)

    resp = svc.spreadsheets().values().get(spreadsheetId=SHEET_ID, range=RANGE).execute()
    rows = resp.get("values", [])

    submissions = []
    for row in rows:
        row = row + [""] * (len(FIELDS) - len(row))
        submissions.append(dict(zip(FIELDS, row)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(submissions, indent=2, ensure_ascii=False))
    print(f"fetch_submissions: wrote {len(submissions)} rows to {OUT}")


if __name__ == "__main__":
    main()
