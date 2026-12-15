# TUG design drop (reference only – not served)

The customer's pages, unchanged. Their `src/build.py` generates the `.html` files from `src/` partials.
Our live version is `/benefits` (`app/routers/tug_new.py`, templates in `app/pages/tug/`).

## Where their pieces live in our code

| Theirs (`src/build.py` / partials) | Ours |
|---|---|
| `head.html`, `header.html`, `footer.html`, `script.html` | `app/pages/tug/base.html` |
| `cta`, `field`, `card_shell`, `partner_hero`, `voucher_sidebar`, `booking_sidebar`, `description`, `content_grid`, `stats`, `login_hero` | macros of the same name in `app/pages/tug/_components.html` |
| `home_main.html` | `app/pages/tug/home.html` |
| `listing_page` + `page_dining/coffee/experiences` dicts | `app/pages/tug/listing.html` + `app/core/tug_content.py` |
| `page_spur/bootlegger/acrobranch` | `app/pages/tug/partner.html` |
| `page_voucher`, `page_booking`, `page_login`, `page_login_failed` | `voucher.html`, `booking_confirmation.html`, `login.html`, `login_failed.html` |
| `assets.json` (`{{a:key}}`) | `app/core/tug_assets.json` (`{{ a('key') }}`) |

## Porting a new drop

1. Overwrite this folder with the new `.html` files and `src/` (not the Figma file or fonts).
2. `git diff design/tug` – that is the full list of changes.
3. Apply each hunk to the matching file above. Keep their classes verbatim; only data goes in `{{ }}`.
4. New/changed images: add the key + their URL to `app/core/tug_assets.json`, then run
   `python scripts/upload_tug_assets.py` to move it to blob storage.

## Deliberate differences from the design

- Header search / bell / avatar and the "My Account" nav link are hidden.
- Voucher download icon is hidden (the voucher is emailed).
- Partner logos use one rule (`object-contain`) instead of per-partner positioning.
- Hero title size / alignment is chosen from data (name length, category) instead of hand-tuned per partner.
- Featured partner on the home page rotates daily via `book_partner.featured_date` (see `FEATURED_SQL` in `app/routers/tug_new.py`).
- Partners only have `logo_image` + `landing_image`: listing tiles (their `card-*.png`) are built from the logo on a white card,
  and the hero uses `landing_image` on mobile too (cropped by `object-cover`) instead of a separate mobile crop.
