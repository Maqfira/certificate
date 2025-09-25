# certificates/services.py
import gspread
from django.conf import settings

def get_certificate_data(cert_id):
    gc = gspread.service_account(filename=settings.GOOGLE_SHEETS_CREDENTIALS)
    sheet = gc.open_by_key(settings.GOOGLE_SHEETS_ID).sheet1
    
    records = sheet.get_all_records()
    
    for row in records:
        if row.get("ID") == cert_id:
            return row
    return None
