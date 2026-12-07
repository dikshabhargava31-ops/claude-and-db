#!/usr/bin/env python3
"""Google Drive "To post" folder for the Instagram scheduler.

Reels go into a Drive folder with one subfolder per account (named after the short name in
accounts.json, or the Instagram username). This module signs in as a Google service account
that the folder is shared with (read-only), lists the videos, and downloads one at posting time.

  python3 instagram/gdrive.py sync   writes instagram/drive.json: every video, its account and size
  python3 instagram/gdrive.py check  lists what it sees, writes nothing

Settings (GitHub secrets):
  GOOGLE_SERVICE_ACCOUNT  the service account's JSON key
  DRIVE_FOLDER_ID         the "To post" folder's id (the part after /folders/ in its link)

A post's media can be drive://<file id>/<name>.mp4: the scheduler downloads the video from Drive
and hands Instagram a temporary link to it (see TempRelease in ig_scheduler.py).
"""
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("IG_DATA_DIR") or HERE).resolve()   # see ig_scheduler.py
DRIVE_FILE = DATA_DIR / "drive.json"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
API = "https://www.googleapis.com/drive/v3"
SCOPE = "https://www.googleapis.com/auth/drive.readonly"
VIDEO_TYPES = {"video/mp4": ".mp4", "video/quicktime": ".mov"}
_token = {"value": "", "expires": 0.0}


class DriveError(Exception):
    pass


def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _service_account():
    raw = os.environ.get("GOOGLE_SERVICE_ACCOUNT", "").strip()
    if not raw:
        raise DriveError("GOOGLE_SERVICE_ACCOUNT isn't set, so the scheduler can't open Google Drive")
    try:
        info = json.loads(raw)
        return info["client_email"], info["private_key"], info.get("token_uri", "https://oauth2.googleapis.com/token")
    except (ValueError, KeyError):
        raise DriveError("GOOGLE_SERVICE_ACCOUNT isn't a service account JSON key") from None


def access_token():
    """A Drive access token for the service account (a signed JWT exchanged for a token)."""
    if _token["value"] and time.time() < _token["expires"] - 60:
        return _token["value"]
    email, key, token_uri = _service_account()
    now = int(time.time())
    header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claims = _b64(json.dumps({"iss": email, "scope": SCOPE, "aud": token_uri, "iat": now, "exp": now + 3600}).encode())
    unsigned = f"{header}.{claims}".encode()
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(key)
        key_path = f.name
    try:
        signed = subprocess.run(["openssl", "dgst", "-sha256", "-sign", key_path], input=unsigned,
                                capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        raise DriveError("couldn't sign in to Google Drive with the service account key") from None
    finally:
        os.unlink(key_path)
    body = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                   "assertion": f"{unsigned.decode()}.{_b64(signed)}"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(token_uri, data=body), timeout=60) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        raise DriveError(f"Google refused the service account key ({e.code})") from None
    _token.update(value=data["access_token"], expires=time.time() + int(data.get("expires_in", 3600)))
    return _token["value"]


def _get(path, params=None, raw=False, timeout=60):
    url = f"{API}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token()}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read() if raw else json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            message = json.load(e).get("error", {}).get("message", "")
        except ValueError:
            message = ""
        if e.code == 404:
            raise DriveError("Drive can't find that file or folder; is it shared with the service account?") from None
        raise DriveError(f"Google Drive said {e.code}: {message}".rstrip(": ")) from None
    except urllib.error.URLError as e:
        raise DriveError(f"network error reaching Google Drive: {e.reason}") from None


def _children(folder_id, query):
    """Everything directly in a folder that matches query (shared drives included)."""
    items, page = [], None
    while True:
        params = {"q": f"'{folder_id}' in parents and trashed = false and ({query})",
                  "fields": "nextPageToken, files(id, name, mimeType, size, createdTime, modifiedTime)",
                  "pageSize": 1000, "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"}
        if page:
            params["pageToken"] = page
        data = _get("files", params)
        items += data.get("files", [])
        page = data.get("nextPageToken")
        if not page:
            return items


def _plain(name):
    """Letters and digits only, lowercase: 'IPA institute_iit jee' -> 'ipainstituteiitjee'."""
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def _account_for(folder_name, accounts):
    """The account short name a subfolder stands for: its short name or its Instagram username,
    ignoring capitals, spaces, dots, underscores and an @ (so 'everything_cuet' is @everythingcuet)."""
    key = _plain(folder_name)
    if not key:
        return None
    for short, username in accounts.items():
        if key in (_plain(short), _plain(username)):
            return short
    return None


def media_ref(file_id, name, mime):
    """posts.csv media value for a Drive video: drive://<id>/<safe name with the right extension>."""
    ext = VIDEO_TYPES.get(mime, Path(name).suffix.lower() or ".mp4")
    stem = re.sub(r"[^\w.-]+", "-", Path(name).stem).strip("-.")[:80] or "video"
    return f"drive://{file_id}/{stem}{ext}"


def is_drive(url):
    return url.startswith("drive://")


def download(url):
    """The bytes of the Drive video a drive:// link points at."""
    file_id = urllib.parse.urlparse(url).netloc
    if not re.fullmatch(r"[\w-]{10,}", file_id or ""):
        raise DriveError(f"'{url}' isn't a Drive link the scheduler made")
    return _get(f"files/{file_id}", {"alt": "media", "supportsAllDrives": "true"}, raw=True, timeout=600)


def inbox(folder_id, accounts):
    """The videos in each account's subfolder, newest first, and subfolders that match no account."""
    files, unknown = [], []
    for sub in _children(folder_id, "mimeType = 'application/vnd.google-apps.folder'"):
        account = _account_for(sub["name"], accounts)
        if not account:
            unknown.append(sub["name"])
            continue
        query = " or ".join(f"mimeType = '{m}'" for m in VIDEO_TYPES)
        for f in _children(sub["id"], query):
            files.append({"id": f["id"], "name": f["name"], "account": account, "folder": sub["name"],
                          "size": int(f.get("size") or 0), "created": f.get("createdTime", ""),
                          "modified": f.get("modifiedTime", ""), "media": media_ref(f["id"], f["name"], f["mimeType"])})
    files.sort(key=lambda f: f["created"], reverse=True)
    return files, sorted(unknown)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    folder_id = os.environ.get("DRIVE_FOLDER_ID", "").strip()
    if cmd not in ("sync", "check"):
        raise SystemExit("usage: gdrive.py sync|check")
    if not folder_id:
        raise SystemExit("DRIVE_FOLDER_ID isn't set: add the To post folder's id as a repository secret")
    accounts = json.loads(ACCOUNTS_FILE.read_text())
    try:
        files, unknown = inbox(folder_id, accounts)
    except DriveError as e:
        raise SystemExit(f"ERROR    {e}")
    for f in files:
        print(f"  {f['account']:<20} {f['size'] / 1048576:7.1f} MB  {f['name']}")
    for name in unknown:
        print(f"WARNING  subfolder '{name}' doesn't match an account in accounts.json; its videos are skipped")
    print(f"{len(files)} videos in Drive")
    if cmd == "sync":
        old = json.loads(DRIVE_FILE.read_text()) if DRIVE_FILE.exists() else {}
        new = {"files": files, "unknown_folders": unknown}
        if {k: old.get(k) for k in new} != new:
            new["synced_at"] = datetime.now(timezone.utc).isoformat(timespec="minutes")
            DRIVE_FILE.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")
            print("drive.json updated")
        else:
            print("drive.json unchanged")


if __name__ == "__main__":
    main()
