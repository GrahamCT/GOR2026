import json
import os
import re
from fastapi.templating import Jinja2Templates

from app.services.media import media_url

templates = Jinja2Templates(directory="app/pages")

_version_file = "version.txt"
if os.path.exists(_version_file):
    with open(_version_file) as _f:
        _version = _f.read().strip()
else:
    _version = "dev"

templates.env.globals["app_version"] = _version
templates.env.globals["media_url"] = media_url

# TUG redesign: design asset keys -> URL. The customer's markup uses {{a:key}};
# in our templates that is {{ a('key') }}. Values start as their CDN URLs and
# scripts/upload_tug_assets.py rewrites them to blob paths (tug/<key>.<ext>).
with open(os.path.join(os.path.dirname(__file__), "tug_assets.json")) as _f:
    _tug_assets = json.load(_f)


def tug_asset(key: str) -> str:
    return media_url(_tug_assets[key])


templates.env.globals["a"] = tug_asset
# For HTML snippets held in Python (app/core/tug_content.py) that use {asset-key}
templates.env.filters["assets"] = lambda html: re.sub(r"\{([\w-]+)\}", lambda m: tug_asset(m.group(1)), html)
