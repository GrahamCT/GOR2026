import os
import csv
import shutil
import glob
from datetime import date
import pyodbc
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from dotenv import load_dotenv

DOWNLOADS = os.path.join(os.path.expanduser("~"), "Downloads")
DEST = r"\\CTI-AZURE-SQL1\Backup"
RECIPIENTS_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "report_recipients.csv")

PATTERNS = [
    ("export_export-bookreport_*.csv", "export_export-bookreport.csv"),
    ("export_Export-establishmentReport_*.csv", "export_Export-establishmentReport.csv"),
]

def newest_match(folder: str, pattern: str) -> str | None:
    matches = glob.glob(os.path.join(folder, pattern))
    if not matches:
        return None
    # Pick most recently modified (in case there are multiple)
    return max(matches, key=os.path.getmtime)

def load_recipients(path: str) -> list[str]:
    """Read email addresses from the first column of the CSV (header row optional, ';' tolerated)."""
    recipients = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row:
                continue
            for email in row[0].split(";"):
                email = email.strip()
                if "@" in email and email not in recipients:
                    recipients.append(email)
    return recipients

def subject_from_filename(filename: str) -> str:
    """Booking_report_2026_November_09.xlsx -> Booking Report 2026 November 09"""
    stem = os.path.splitext(os.path.basename(filename))[0]
    return " ".join(part.capitalize() for part in stem.split("_") if part)

def email_report(filepath: str):
    recipients = load_recipients(RECIPIENTS_CSV)
    if not recipients:
        print(f"❌ No recipients found in {RECIPIENTS_CSV}")
        return

    subject = subject_from_filename(filepath)

    # Open the spreadsheet for review before asking to send
    os.startfile(filepath)
    print()
    print(f"📧 Subject:    {subject}")
    print(f"📎 Attachment: {filepath}")
    print(f"👥 To ({len(recipients)}):")
    for r in recipients:
        print(f"     {r}")
    print()
    answer = input("Review the spreadsheet. Send email? Type 'Yes' to send: ").strip().lower()
    if answer not in ("yes", "y"):
        print("✋ Email not sent.")
        return

    import win32com.client  # Windows/Outlook only; requires pywin32

    outlook = win32com.client.Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)  # olMailItem
    mail.To = "; ".join(recipients)
    mail.Subject = subject
    mail.Body = (
        "Hi all,\n\n"
        f"Please find attached the {subject}.\n\n"
        "Kind regards"
    )
    mail.Attachments.Add(os.path.abspath(filepath))
    mail.Send()
    print(f"✅ Email sent to {len(recipients)} recipients.")

def main():
    os.makedirs(DEST, exist_ok=True)

    renamed_files = []

    # 1 + 2: find in Downloads and rename to fixed names
    for pattern, fixed_name in PATTERNS:
        src = newest_match(DOWNLOADS, pattern)
        if not src:
            print(f"❌ Not found in Downloads: {pattern}")
            return

        fixed_path = os.path.join(DOWNLOADS, fixed_name)

        # If fixed name already exists in Downloads, remove it to allow rename
        if os.path.exists(fixed_path):
            os.remove(fixed_path)

        os.rename(src, fixed_path)
        print(f"✅ Renamed: {os.path.basename(src)} -> {fixed_name}")
        renamed_files.append(fixed_path)

    # 3 + 4: delete old copies in DEST, then copy new ones across
    for src_path in renamed_files:
        dest_path = os.path.join(DEST, os.path.basename(src_path))

        if os.path.exists(dest_path):
            os.remove(dest_path)
            print(f"🗑️ Removed existing in DEST: {os.path.basename(dest_path)}")

        shutil.copy2(src_path, dest_path)
        print(f"📄 Copied to DEST: {dest_path}")

    # Run spFullWeeklyReport and copy results to clipboard
    load_dotenv()
    conn_str = os.environ["TUG_CONN_STRING"]
    print("⏳ Running spFullWeeklyReport...")
    with pyodbc.connect(conn_str) as conn:
        cursor = conn.execute("EXEC spFullWeeklyReport")
        while cursor.description is None:
            if not cursor.nextset():
                raise RuntimeError("spFullWeeklyReport returned no result set")
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    today = date.today()
    filename = f"Booking_report_{today.year}_{today.strftime('%B')}_{today.strftime('%d')}.xlsx"
    filepath = os.path.join(DOWNLOADS, filename)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(columns)
    for row in rows:
        ws.append([v if v is not None else "" for v in row])

    if rows:
        ref = f"A1:{get_column_letter(len(columns))}{len(rows) + 1}"
        table = Table(displayName="BookingReport", ref=ref)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium4",
            showRowStripes=True,
            showColumnStripes=False,
            showFirstColumn=False,
            showLastColumn=False,
        )
        ws.add_table(table)

    for idx, col in enumerate(columns, start=1):
        width = max(len(str(col)), *(len(str(r[idx - 1] or "")) for r in rows)) if rows else len(str(col))
        ws.column_dimensions[get_column_letter(idx)].width = min(width + 4, 60)

    wb.save(filepath)
    print(f"📊 {len(rows)} rows written to {filepath}")

    email_report(filepath)

    print("🎉 Done.")

if __name__ == "__main__":
    print("Processing Started...")
    main()
