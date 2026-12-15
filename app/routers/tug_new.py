"""TUG site at /benefits (customer layouts in design/tug). Replaced the old tug.py / tug_v2.py routers."""
from datetime import datetime

from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse

import app.services.dal as DAL
from app.core.templates import templates
from app.core.tug_content import CATEGORIES, CATEGORY_BY_ID, NAV, PREFIX
from app.services import tug as tug_service

router = APIRouter(prefix=PREFIX, tags=["benefits_new"])

COOKIE_AGE = 60 * 60 * 4

PARTNER_SQL = """
    select p.*, c.cateogory, c.write_up_label, c.offer_label
    from book_Partner p join book_category c on p.book_category_id = c.id
    where p.id = ?
"""
CUSTOMER_SQL = "select id, first_name, last_name, email_address, mobile_number from customer where id = ?"

# Featured partner of the day. One partner per (SA) day: keep today's pick if there is one, else
# pick a random eligible partner not featured this cycle (featured_date is null). When every
# eligible partner has had a turn, clear the dates and start a new cycle. Eligible = what the
# listing pages show (tug_getPartners): active, with images, and dining/coffee need a free voucher.
# The lock makes concurrent first-loads of the day agree on one partner.
FEATURED_SQL = """
SET NOCOUNT ON;
DECLARE @today date = CAST(SYSDATETIMEOFFSET() AT TIME ZONE 'South Africa Standard Time' AS date);
DECLARE @eligible TABLE (id int PRIMARY KEY, featured_date date NULL);

BEGIN TRAN;
EXEC sp_getapplock @Resource = 'tug_featured_partner', @LockMode = 'Exclusive', @LockOwner = 'Transaction';

INSERT @eligible
SELECT p.id, p.featured_date
FROM book_partner p
WHERE p.isActive = 1
  AND p.book_category_id IN (1, 2, 3)
  AND ISNULL(p.logo_image, '') <> '' AND ISNULL(p.landing_image, '') <> ''
  AND (p.book_category_id = 3
       OR EXISTS (SELECT 1 FROM book_voucher v WHERE v.book_partner_id = p.id AND v.voucher_status = 0));

IF NOT EXISTS (SELECT 1 FROM @eligible WHERE featured_date = @today)
BEGIN
    IF NOT EXISTS (SELECT 1 FROM @eligible WHERE featured_date IS NULL)
    BEGIN
        UPDATE book_partner SET featured_date = NULL WHERE featured_date IS NOT NULL;
        UPDATE @eligible SET featured_date = NULL;
    END

    UPDATE book_partner SET featured_date = @today
    WHERE id = (SELECT TOP 1 id FROM @eligible WHERE featured_date IS NULL ORDER BY NEWID());
END

COMMIT;

SELECT TOP 1 p.*, c.category_header
FROM book_partner p
JOIN book_category c ON p.book_category_id = c.id
WHERE p.featured_date = @today AND p.id IN (SELECT id FROM @eligible);
"""


def _render(request: Request, template: str, active_nav: str = "", **ctx):
    ctx.update(request=request, prefix=PREFIX, nav=NAV, active_nav=active_nav)
    return templates.TemplateResponse(f"tug/{template}", ctx)


def _redirect(request: Request, url: str):
    """HTMX requests need HX-Redirect; normal requests a 303."""
    if request.headers.get("hx-request"):
        r = Response(status_code=204)
        r.headers["HX-Redirect"] = url
        return r
    return RedirectResponse(url, status_code=303)


def _customer(request: Request):
    """The logged-in customer row, or None."""
    customer_id = request.cookies.get("customer_id")
    if not customer_id:
        return None
    rows = DAL.dal(1, CUSTOMER_SQL, (customer_id,))
    return rows[0] if rows else None


def _partner(partner_id: int):
    rows = DAL.dal(1, PARTNER_SQL, (partner_id,))
    return rows[0] if rows else None


# ── Login ────────────────────────────────────────────────────────────────────

@router.get("/")
async def login(request: Request):
    response = _render(request, "login.html")
    response.delete_cookie("customer_id")
    return response


@router.post("/tug_login")
async def tug_login(request: Request, mobile_number: str = Form(...)):
    customer = DAL.dal(1, "exec tug_GetInstantCustomer ?", (mobile_number.strip(),))
    if not customer or customer[0]["status"] != "ACTIVE":
        return _redirect(request, f"{PREFIX}/login-failed")

    response = _redirect(request, f"{PREFIX}/home")
    response.set_cookie(key="customer_id", value=str(customer[0]["client_id"]),
                        httponly=True, secure=False, samesite="lax", max_age=COOKIE_AGE)
    return response


@router.get("/login-failed")
async def login_failed(request: Request):
    return _render(request, "login_failed.html")


# ── Pages ────────────────────────────────────────────────────────────────────

@router.get("/home")
async def home(request: Request):
    if not _customer(request):
        return _redirect(request, f"{PREFIX}/")

    try:
        featured = DAL.dal(1, FEATURED_SQL)
    except Exception as e:  # never let the banner take the home page down
        print(f"Featured partner error: {e}")
        featured = None
    featured = featured[0] if featured else None
    return _render(request, "home.html", "Rewards", featured=featured)


@router.get("/partner/{partner_id}", response_class=HTMLResponse)
async def partner_page(request: Request, partner_id: int):
    customer = _customer(request)
    if not customer:
        return _redirect(request, f"{PREFIX}/")

    partner = _partner(partner_id)
    if not partner or partner["book_category_id"] not in CATEGORY_BY_ID:
        return HTMLResponse("Partner not found", status_code=404)

    slug = CATEGORY_BY_ID[partner["book_category_id"]]
    branches = DAL.dal(1, "select id, branch_name from book_branch where partner_id = ? order by branch_name", (partner_id,)) or []
    return _render(request, "partner.html", CATEGORIES[slug]["nav"],
                   partner=partner, customer=customer, cat=CATEGORIES[slug], cat_slug=slug,
                   branches=[(b["id"], b["branch_name"]) for b in branches],
                   now_min=datetime.now().strftime("%Y-%m-%dT%H:%M"))


@router.post("/request_voucher", response_class=HTMLResponse)
async def request_voucher(request: Request,
                          name: str = Form(...), email: str = Form(...), phone: str = Form(...),
                          partner_id: int = Form(...)):
    customer = _customer(request)
    if not customer:
        return _redirect(request, f"{PREFIX}/")
    partner = _partner(partner_id)
    if not partner or partner["book_category_id"] not in (1, 2):
        return HTMLResponse("Partner not found", status_code=404)

    voucher = tug_service.assign_voucher(partner, customer, email)
    slug = CATEGORY_BY_ID[partner["book_category_id"]]
    return _render(request, "voucher.html", CATEGORIES[slug]["nav"],
                   partner=partner, customer=customer, cat=CATEGORIES[slug], voucher_number=voucher)


@router.post("/manage_booking", response_class=HTMLResponse)
async def manage_booking(request: Request,
                         book_name: str = Form(...), book_email: str = Form(...), book_phone: str = Form(...),
                         book_branch_id: int = Form(...), book_datetime: str = Form(...),
                         book_guests: int = Form(...), partner_id: int = Form(...)):
    customer = _customer(request)
    if not customer:
        return _redirect(request, f"{PREFIX}/")
    partner = _partner(partner_id)
    if not partner:
        return HTMLResponse("Partner not found", status_code=404)

    tug_service.record_booking(customer["id"], partner_id, partner["partner_name"], book_branch_id,
                               book_datetime, book_guests, book_name, book_email, book_phone)
    return _render(request, "booking_confirmation.html", "Experiences",
                   partner=partner, book_name=book_name, book_email=book_email, book_phone=book_phone,
                   book_guests=book_guests, book_date_display=tug_service.format_booking_date(book_datetime))


# ── Old /benefits URLs (pre-redesign site) ──────────────────────────────────
# Bookmarks and emails may still point at these; send them to the nearest new page.

@router.get("/select/{category_id}")
async def legacy_select(request: Request, category_id: int):
    slug = CATEGORY_BY_ID.get(category_id)
    return _redirect(request, f"{PREFIX}/{slug}" if slug else f"{PREFIX}/home")


@router.get("/landing")
async def legacy_landing(request: Request):
    category = request.cookies.get("category", "")
    slug = CATEGORY_BY_ID.get(int(category)) if category.isdigit() else None
    return _redirect(request, f"{PREFIX}/{slug}" if slug else f"{PREFIX}/home")


@router.get("/partner/{partner_id}/detail")
async def legacy_partner_detail(request: Request, partner_id: int):
    return _redirect(request, f"{PREFIX}/partner/{partner_id}")


# Registered last so it doesn't shadow the fixed paths above.
# Old /category, /partners, /support and /fonts aren't categories: send them home.
LEGACY_HOME = {"category", "partners", "support", "fonts"}
@router.get("/{slug}")
async def listing(request: Request, slug: str):
    if slug in LEGACY_HOME:
        return _redirect(request, f"{PREFIX}/home")
    if slug not in CATEGORIES:
        return HTMLResponse("Not found", status_code=404)
    if not _customer(request):
        return _redirect(request, f"{PREFIX}/")

    cat = CATEGORIES[slug]
    partners = DAL.dal(1, "exec tug_getPartners ?", (cat["id"],)) or []
    return _render(request, "listing.html", cat["nav"], cat=cat, partners=partners)
