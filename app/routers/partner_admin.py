import json
import os
import re
from datetime import datetime

import pyodbc
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse

from app.core.templates import templates
from app.services import media
from app.services.dal import CONN_STRING, generic_execute, generic_fetch_data

router = APIRouter(prefix="/partner_admin", tags=["partner_admin"])

PARTNERS_QUERY = """
    SELECT p.id, p.partner_name, c.cateogory, p.isActive
    FROM book_Partner p
    JOIN book_category c ON p.book_category_id = c.id
"""

CATEGORIES_QUERY = "SELECT id, cateogory FROM book_category ORDER BY cateogory"

def _slug(name: str) -> str:
    name = name.lower().strip()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def _validate_uploads(*uploads: UploadFile) -> None:
    """Reject the request before anything is saved if any image is invalid."""
    for upload in uploads:
        if upload and upload.filename:
            try:
                media.validate_image(upload)
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))


def _save_upload(upload: UploadFile, prefix: str, slug: str, category_id: int) -> str:
    """Save uploaded file and return the DB path string (partners/filename).

    The timestamp gives each upload a new URL, so browsers don't show a cached old image.
    """
    ext = os.path.splitext(upload.filename)[1].lower()
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    path = f"partners/{prefix}_cat{category_id}_{slug}_{stamp}{ext}"
    media.upload_image(upload, path)
    return path


@router.get("/")
async def partner_admin_index(request: Request):
    partners = generic_fetch_data(PARTNERS_QUERY) or []
    context = {"request": request, "partners": partners}
    return templates.TemplateResponse("partner_admin/index.html", context)


# ── Add ──────────────────────────────────────────────────────────────────────

@router.get("/add-form", response_class=HTMLResponse)
async def partner_add_form(request: Request):
    categories = generic_fetch_data(CATEGORIES_QUERY) or []
    return templates.TemplateResponse(
        "partner_admin/_add_modal.html",
        {"request": request, "categories": categories},
    )


@router.post("/save", response_class=HTMLResponse)
async def partner_save(
    request: Request,
    partner_name: str = Form(...),
    book_category_id: int = Form(...),
    partner_write_up: str = Form(""),
    partner_offer: str = Form(""),
    logo_image: UploadFile = File(None),
    landing_image: UploadFile = File(None),
):
    _validate_uploads(logo_image, landing_image)
    slug = _slug(partner_name)

    logo_path = ""
    if logo_image and logo_image.filename:
        logo_path = _save_upload(logo_image, "logo", slug, book_category_id)

    landing_path = ""
    if landing_image and landing_image.filename:
        landing_path = _save_upload(landing_image, "landing", slug, book_category_id)

    sql = """
        INSERT INTO book_partner
            (partner_name, logo_image, landing_image, partner_write_up,
             partner_offer, book_category_id, create_date)
        VALUES (?, ?, ?, ?, ?, ?, GETDATE())
    """
    generic_execute(sql, (partner_name, logo_path, landing_path,
                          partner_write_up, partner_offer, book_category_id))

    partners = generic_fetch_data(PARTNERS_QUERY) or []
    response = templates.TemplateResponse(
        "partner_admin/_table_rows.html",
        {"request": request, "partners": partners},
    )
    response.headers["HX-Trigger"] = "closePartnerModal"
    return response


# ── Vouchers ─────────────────────────────────────────────────────────────────

@router.get("/{partner_id}/voucher-form", response_class=HTMLResponse)
async def partner_voucher_form(request: Request, partner_id: int):
    return templates.TemplateResponse(
        "partner_admin/_voucher_modal.html",
        {"request": request, "partner_id": partner_id},
    )


@router.post("/{partner_id}/add-vouchers", response_class=HTMLResponse)
async def partner_add_vouchers(
    request: Request,
    partner_id: int,
    voucher_codes: str = Form(""),
):
    lines = [ln.strip() for ln in voucher_codes.splitlines() if ln.strip()]
    added = 0
    skipped = 0
    sql = """
        INSERT INTO book_voucher (book_partner_id, voucher_number, voucher_status)
        VALUES (?, ?, 0)
    """
    with pyodbc.connect(CONN_STRING) as conn:
        cursor = conn.cursor()
        for code in lines:
            try:
                cursor.execute(sql, (partner_id, code))
                conn.commit()
                added += 1
            except pyodbc.IntegrityError:
                skipped += 1
            except Exception as e:
                print(f"Voucher insert error for {code}: {e}")
                skipped += 1

    response = HTMLResponse("")
    response.headers["HX-Trigger"] = json.dumps({
        "closeVoucherModal": True,
        "showVoucherToast": {"added": added, "skipped": skipped},
    })
    return response


# ── Used Vouchers ────────────────────────────────────────────────────────────

@router.get("/used-vouchers")
async def used_vouchers(request: Request):
    vouchers = generic_fetch_data("exec spBook_get_used_vouchers") or []
    return templates.TemplateResponse(
        "partner_admin/used_vouchers.html",
        {"request": request, "vouchers": vouchers},
    )


# ── Edit ─────────────────────────────────────────────────────────────────────

@router.get("/{partner_id}/edit-form", response_class=HTMLResponse)
async def partner_edit_form(request: Request, partner_id: int):
    rows = generic_fetch_data(
        "SELECT * FROM book_partner WHERE id = ?", (partner_id,)
    )
    partner = rows[0] if rows else None
    categories = generic_fetch_data(CATEGORIES_QUERY) or []
    return templates.TemplateResponse(
        "partner_admin/_edit_modal.html",
        {"request": request, "partner": partner, "categories": categories},
    )


@router.post("/{partner_id}/update", response_class=HTMLResponse)
async def partner_update(
    request: Request,
    partner_id: int,
    partner_name: str = Form(...),
    book_category_id: int = Form(...),
    partner_write_up: str = Form(""),
    partner_offer: str = Form(""),
    existing_logo: str = Form(""),
    existing_landing: str = Form(""),
    is_active: str = Form("0"),
    tagline: str = Form(""),
    is_featured: str = Form("0"),
    logo_image: UploadFile = File(None),
    landing_image: UploadFile = File(None),
):
    _validate_uploads(logo_image, landing_image)
    slug = _slug(partner_name)

    logo_path = existing_logo
    if logo_image and logo_image.filename:
        logo_path = _save_upload(logo_image, "logo", slug, book_category_id)

    landing_path = existing_landing
    if landing_image and landing_image.filename:
        landing_path = _save_upload(landing_image, "landing", slug, book_category_id)

    sql = """
        UPDATE book_partner
        SET partner_name = ?,
            logo_image = ?,
            landing_image = ?,
            partner_write_up = ?,
            partner_offer = ?,
            book_category_id = ?,
            isActive = ?,
            tagline = ?,
            is_featured = ?
        WHERE id = ?
    """
    generic_execute(sql, (partner_name, logo_path, landing_path,
                          partner_write_up, partner_offer,
                          book_category_id, int(is_active == "1"),
                          tagline.strip() or None,
                          int(is_featured == "1"),
                          partner_id))

    partners = generic_fetch_data(PARTNERS_QUERY) or []
    response = templates.TemplateResponse(
        "partner_admin/_table_rows.html",
        {"request": request, "partners": partners},
    )
    response.headers["HX-Trigger"] = "closePartnerModal"
    return response
