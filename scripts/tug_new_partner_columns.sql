-- New book_partner columns for the TUG redesign (/benefits_new).
-- Run once per database (DEV, QA, PROD) before deploying the redesign
-- or the updated partner admin form. Safe to re-run.
-- Images: only logo_image + landing_image are used (listing tiles are built from the logo,
-- mobile hero is a crop of landing_image).
-- Both columns are optional: blank tagline is hidden. The voucher headline ('UP TO R100 OFF')
-- comes from the category (app/core/tug_content.py), as on the live site.

IF COL_LENGTH('book_partner', 'tagline') IS NULL
    ALTER TABLE book_partner ADD tagline NVARCHAR(255) NULL;             -- line under the name in the hero

IF COL_LENGTH('book_partner', 'is_featured') IS NULL
    ALTER TABLE book_partner ADD is_featured BIT NOT NULL CONSTRAINT DF_book_partner_is_featured DEFAULT 0;

-- Featured partner of the day: the date this partner was last featured in the current
-- rotation cycle (NULL = not yet featured this cycle). Managed by /benefits_new/home.
IF COL_LENGTH('book_partner', 'featured_date') IS NULL
    ALTER TABLE book_partner ADD featured_date DATE NULL;
