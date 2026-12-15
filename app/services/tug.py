"""Voucher + booking business logic for the TUG site (/benefits, app/routers/tug_new.py)."""
import os
from datetime import datetime
from html import escape

import app.services.dal as DAL
from app.services import comms

BOOKING_EMAIL = os.getenv("BOOKING_EMAIL", "diningrewards@gorhino.co.za")

# SendGrid dynamic template per book_category_id
VOUCHER_TEMPLATES = {
    1: "d-cf770a728cf04053bddf62d23bde823d",
    2: "d-67dbc5897de0418690ca15e01797c024",
    3: "d-5f0a4132ab114d2d839daaf467c47747",
}


def assign_voucher(partner: dict, customer: dict, to_email: str):
    """Assign the next voucher for this partner to the customer and email it. Returns the voucher number."""
    voucher = DAL.exec_sp("exec tug_AssignVoucher ?,?", (partner["id"], customer["id"]))

    template_data = {
        "first_name": customer["first_name"],
        "last_name": customer["last_name"],
        "voucher": voucher,
        "partner": partner["partner_name"],
    }
    subject = f"Your {partner['partner_name']} voucher"
    comms.send_email_template(to_email, subject, template_data, VOUCHER_TEMPLATES[partner["book_category_id"]])
    return voucher


def format_booking_date(book_datetime: str) -> str:
    try:
        dt = datetime.strptime(book_datetime, "%Y-%m-%dT%H:%M")
        return f"{dt.day} {dt:%B %Y}"
    except ValueError:
        return book_datetime


def record_booking(customer_id: int, partner_id: int, partner_name: str, branch_id: int,
                   book_datetime: str, guests: int, name: str, email: str, phone: str) -> str:
    """Save the booking and email the bookings inbox. Returns the branch name."""
    branch_row = DAL.dal(1, "select branch_name from book_branch where id = ?", (branch_id,))
    book_branch = branch_row[0]["branch_name"] if branch_row else str(branch_id)

    # The form sends "YYYY-MM-DDTHH:MM", which SQL Server's datetime can't parse as a string: pass a datetime.
    booking_dt = datetime.strptime(book_datetime, "%Y-%m-%dT%H:%M")
    sql = "insert into book_booking_tug (client_id, partner_id, booking_date, branch, num_guests) values (?,?,?,?,?)"
    if DAL.dal(0, sql, (customer_id, partner_id, booking_dt, book_branch, guests)) != "ok":
        # dal() swallows the error; don't show the member a confirmation for a booking we didn't save
        raise RuntimeError("Booking could not be saved")

    rows = [("Name", name), ("Mobile", phone), ("Email", email), ("Partner", partner_name),
            ("Branch", book_branch), ("Booking Date", book_datetime), ("Guests", guests)]
    row_html = "".join(
        f'<tr><td style="font-weight: bold; width: 40%;">{label}:</td><td>{escape(str(value))}</td></tr>'
        for label, value in rows
    )
    body = f"""
<table width="100%" cellpadding="0" cellspacing="0" style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
  <tr><td align="center">
    <table width="500" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; padding: 20px; border: 1px solid #e0e0e0;">
      <tr><td style="font-size: 20px; font-weight: bold; padding-bottom: 15px; color: #333333;">📅 New Booking Received</td></tr>
      <tr><td style="border-top: 1px solid #e0e0e0; padding-top: 15px;"></td></tr>
      <tr><td><table width="100%" cellpadding="8" cellspacing="0" style="font-size: 14px; color: #444;">{row_html}</table></td></tr>
      <tr><td style="padding-top: 20px; font-size: 12px; color: #888888; text-align: center;">This booking was submitted via your website.</td></tr>
    </table>
  </td></tr>
</table>"""
    comms.GenericSendMail(BOOKING_EMAIL, "New Booking Recieved", body)
    return book_branch
