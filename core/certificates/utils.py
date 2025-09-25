import os
from django.conf import settings
import gspread
from oauth2client.service_account import ServiceAccountCredentials

def get_certificate_from_sheets(cert_id):
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    creds_path = os.path.join(settings.BASE_DIR, "certificates", "credentials.json")
    creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
    client = gspread.authorize(creds)

    spreadsheet_id = "1hmcNK1ccVis7MqUBiBpKnHE-uFxLuQZwTNCNt-S-3s8"
    sheet = client.open_by_key(spreadsheet_id).sheet1

    # Get all rows (first row = header)
    all_rows = sheet.get_all_values()

    if not all_rows or len(all_rows) < 2:
        return None  # no data

    headers = [h.strip().lower() for h in all_rows[0]]  # normalize headers
    data_rows = all_rows[1:]

    for row in data_rows:
        row_dict = {headers[i]: row[i] if i < len(row) else "" for i in range(len(headers))}

        if str(row_dict.get("id", "")).strip() == str(cert_id).strip():
            return {
                "CertificateID": row_dict.get("id"),
                "Name": row_dict.get("full name") or row_dict.get("full_name"),
                "Email": row_dict.get("personal email address") or row_dict.get("personal_email_address"),
                "Program": row_dict.get("program"),
                "Course": row_dict.get("Course/Internship Title") or row_dict.get("course/internship title") or row_dict.get("course_internship_title"),
                "Duration": row_dict.get("duration"),
                "CompletionDate": row_dict.get("completion date") or row_dict.get("completion_date"),
            }

    return None
