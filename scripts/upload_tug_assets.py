"""
Copy the TUG design assets (images + fonts) from the customer's CDN into our blob
container and repoint app/core/tug_assets.json at them.

    python scripts/upload_tug_assets.py            # upload anything still on an external URL
    python scripts/upload_tug_assets.py --force    # re-upload everything from design/tug/src/assets.json

Needs AZURE_STORAGE_CONNECTION_STRING and MEDIA_CONTAINER in .env.
Fonts are served cross-origin, so the storage account needs a CORS rule allowing
GET from the site origins (QA + prod) or the fonts will not load.

When the customer sends a new drop with new/changed assets: copy their
src/assets.json values into app/core/tug_assets.json for the changed keys and re-run.
"""
import json
import mimetypes
import os
import sys
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
MAP_FILE = ROOT / "app/core/tug_assets.json"
BLOB_PREFIX = "tug/"
CACHE_CONTROL = "public, max-age=31536000"

CONTENT_TYPES = {".svg": "image/svg+xml", ".otf": "font/otf", ".woff": "font/woff", ".woff2": "font/woff2"}


def blob_name(key: str, url: str) -> str:
    """Keys like 'font-gilroy-400.otf' carry their own extension; image keys take it from the URL."""
    if Path(key).suffix:
        return BLOB_PREFIX + key
    ext = Path(url.split("?")[0]).suffix.lower() or ".bin"
    return BLOB_PREFIX + key + ext


def main(force: bool) -> None:
    conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    container = os.getenv("MEDIA_CONTAINER")
    if not (conn and container):
        sys.exit("AZURE_STORAGE_CONNECTION_STRING and MEDIA_CONTAINER must be set")

    from azure.storage.blob import BlobServiceClient, ContentSettings

    client = BlobServiceClient.from_connection_string(conn)
    assets = json.loads(MAP_FILE.read_text())
    if force:
        original = json.loads((ROOT / "design/tug/src/assets.json").read_text())
        assets.update(original)

    done = 0
    for key, url in assets.items():
        if not url.startswith(("http://", "https://")):
            continue  # already on blob
        name = blob_name(key, url)
        ext = Path(name).suffix
        ctype = CONTENT_TYPES.get(ext) or mimetypes.guess_type(name)[0] or "application/octet-stream"

        req = urllib.request.Request(url, headers={"User-Agent": "asset-sync/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()

        client.get_blob_client(container=container, blob=name).upload_blob(
            data, overwrite=True,
            content_settings=ContentSettings(content_type=ctype, cache_control=CACHE_CONTROL),
        )
        assets[key] = name
        done += 1
        print(f"{key:28s} -> {name} ({len(data):,} bytes)")
        MAP_FILE.write_text(json.dumps(assets, indent=1))  # save progress as we go

    print(f"\n{done} uploaded. Commit app/core/tug_assets.json.")


if __name__ == "__main__":
    main("--force" in sys.argv)
