import gspread
from google.oauth2.service_account import Credentials

# ---------------- CONFIG ----------------
SPREADSHEET_ID = "1WeAySjhKMjq97tefVxLIZd3NJRTmacFVhfaSBTyXA7Q"
SERVICE_ACCOUNT_FILE = "service_account.json"  # use full path if needed
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SHEET_NAME = "functionhall"
# --------------------------------------

def connect_sheet():
    creds = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES
    )
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID).worksheet(SHEET_NAME)

def load_data():
    sheet = connect_sheet()
    records = sheet.get_all_records()
    headers = sheet.row_values(1)

    hall_col = next(h for h in headers if h.strip().lower() == "functionhall")
    region_col = next(h for h in headers if h.strip().lower() == "region")
    date_cols = headers[3:]  # after S.No, FunctionHall, Region

    return records, hall_col, region_col, date_cols

def get_regions(records, region_col):
    return sorted(set(row[region_col] for row in records))

def get_available_halls(records, hall_col, region_col, region, date):
    halls = []
    for row in records:
        if (
            row[region_col] == region
            and row.get(date, "").lower() == "available"
        ):
            halls.append(row[hall_col])
    return halls
