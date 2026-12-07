#!/usr/bin/env python3
"""Publish scheduled Instagram posts for several accounts through the Instagram Graph API.

Commands:
  check            validate posts.csv and list what is queued
  verify           log in to each account and show its posting quota (posts nothing)
  check-video      check finished videos for audio timing faults (--fix writes repaired copies)
  probe            have Instagram fetch and process a media link without publishing it
  run [--dry-run]  publish every post that is due and not yet published
                   (--watch-hours keeps it running to publish upcoming posts on time)
  refresh-tokens   renew each account's 60-day token (writes one file per secret to --out-dir)

Accounts come from the IG_ACCOUNTS environment variable (a JSON object) or --accounts <file>:
  {"ipa": {"user_id": "1784...", "token": "IGAA...", "api": "instagram"}}
and from the IG_ACCOUNT_1 ... IG_ACCOUNT_10 secrets, one account each: "<name> <user_id> <token>".
"api" is "instagram" (Instagram Login, default) or "facebook" (Facebook Login through a Page;
token refresh then also needs "app_id" and "app_secret").

Only the standard library is used, so it runs on any Python 3.10+ without installing anything.
"""

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
# The schedule (posts.csv, published.json, accounts.json, drive.json) lives in the private
# dikshabhargava31-ops/instagram-schedule repository, under instagram/; the workflows check it out
# and set IG_DATA_DIR to that folder. Without it, the files next to this script are used.
DATA_DIR = Path(os.environ.get("IG_DATA_DIR") or HERE).resolve()
POSTS_FILE = DATA_DIR / "posts.csv"
STATE_FILE = DATA_DIR / "published.json"

GRAPH_VERSION = os.environ.get("IG_GRAPH_VERSION", "v23.0")
DEFAULT_TZ = os.environ.get("IG_TIMEZONE", "Asia/Kolkata")
MAX_ATTEMPTS = 3
MAX_CAROUSEL = 20   # Instagram accepted a 20-item carousel through the API on 6 Nov 2026
RETRY_GAP = timedelta(minutes=10)
WATCH_POLL = timedelta(minutes=2)
REPORTED_SKIPS = set()
RUN_ID = os.environ.get("GITHUB_RUN_ID") or f"local-{os.getpid()}"
CHAIN_HORIZON = timedelta(hours=24)  # keep a run watching whenever a post is due within this
CLAIM_TTL = timedelta(minutes=30)   # a claim older than this (a run that crashed) can be taken over
PARTS_SUFFIX = ".parts.json"
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v"}
TYPES = {"post", "carousel", "reel", "story"}
COLUMNS = ["id", "account", "publish_at", "type", "media", "caption", "first_comment"]
# Optional columns: Instagram usernames separated by spaces or commas (an @ in front is fine).
# collaborators: invited as Collab co-authors (photo, carousel, reel; at most 3);
# user_tags: tagged in the post (photo, reel, the carousel's first photo; at most 20).
MAX_COLLABORATORS = 3
MAX_USER_TAGS = 20
USERNAME_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")


def parse_usernames(text):
    """'@a, b  c' -> ['a', 'b', 'c'], without repeats."""
    names = []
    for part in re.split(r"[\s,]+", text or ""):
        name = part.strip().lstrip("@")
        if name and name.lower() not in [n.lower() for n in names]:
            names.append(name)
    return names


class PostError(Exception):
    pass


# ---------- input ----------

ACCOUNT_SLOT = re.compile(r"^IG_ACCOUNT_\d+$")
ACCOUNT_NAME = re.compile(r"^[a-z0-9_]+$")
ACCOUNT_PROBLEMS = []


def parse_account(raw, source, name=None):
    """An account is JSON ({"user_id": ..., "token": ...}) or "<name> <user_id> <token>".
    Returns (name, account)."""
    raw = raw.strip()
    try:
        acc = json.loads(raw)
    except ValueError:
        if raw.startswith("{"):
            raise SystemExit(f"{source} is not valid JSON. Check the quotes, commas and braces.")
        parts = raw.replace(",", " ").split()
        if len(parts) != 3:
            hint = ""
            if len(parts) == 2 and parts[0].isdigit():
                hint = " It has the user ID and token but no short name at the start."
            elif len(parts) == 1:
                hint = " It has only one value; the user ID or the token is missing."
            elif len(parts) > 3:
                hint = f" It has {len(parts)} values; remove any extra words or spaces."
            raise SystemExit(f"{source} should be the short name, the Instagram user ID and the token, "
                             f"separated by spaces, like: school 17841400000000003 IGAA...{hint}")
        acc = {"name": parts[0], "user_id": parts[1], "token": parts[2]}
    if not isinstance(acc, dict):
        raise SystemExit(f"{source} should describe one account.")
    name = (acc.pop("name", None) or name or "").lower()
    if not ACCOUNT_NAME.match(name):
        raise SystemExit(f"{source}: the short name '{name}' should use only lowercase letters, digits and _.")
    if not acc.get("user_id") or not acc.get("token"):
        raise SystemExit(f"Account '{name}' ({source}) needs both user_id and token.")
    acc.setdefault("api", "instagram")
    acc["source"] = source
    return name, acc


def load_accounts(path):
    """Accounts come from IG_ACCOUNTS (one JSON object) and from the IG_ACCOUNT_1 ... IG_ACCOUNT_10
    secrets, one account each. An account in a numbered secret wins over IG_ACCOUNTS."""
    raw = Path(path).read_text() if path else os.environ.get("IG_ACCOUNTS", "")
    accounts = {}
    if raw.strip():
        try:
            combined = json.loads(raw)
        except ValueError as e:
            raise SystemExit(f"IG_ACCOUNTS is not valid JSON ({e}). Check the quotes, commas and braces.")
        for name, acc in combined.items():
            name, acc = parse_account(json.dumps(acc), "IG_ACCOUNTS", name)
            accounts[name] = acc
    for key in sorted((k for k in os.environ if ACCOUNT_SLOT.match(k)), key=lambda k: int(k.rsplit("_", 1)[1])):
        if os.environ[key].strip():
            # A badly filled slot only loses that account; the others still post.
            try:
                name, acc = parse_account(os.environ[key], key)
            except SystemExit as e:
                ACCOUNT_PROBLEMS.append(str(e))
                print(f"ERROR    {e}")
                continue
            accounts[name] = acc
    return accounts


def parse_time(value, tz_name):
    dt = datetime.fromisoformat(value.strip().replace("T", " "))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(tz_name))
    return dt


def is_parts(url):
    """A video over GitHub's 100 MB file limit is stored as pieces listed in a .parts.json file."""
    return urllib.parse.urlparse(url).path.lower().endswith(PARTS_SUFFIX)


def is_video(url):
    return is_parts(url) or Path(urllib.parse.urlparse(url).path).suffix.lower() in VIDEO_EXTENSIONS


def is_drive(url):
    return url.startswith("drive://")


def download(url):
    """The video at url, or None if it can't be downloaded (the link is then passed on unchanged).
    A drive:// video must download: Instagram can't fetch it from Drive itself."""
    if is_drive(url):
        import gdrive
        try:
            return gdrive.download(url)
        except gdrive.DriveError as e:
            raise PostError(f"Google Drive: {e}") from None
    try:
        with urllib.request.urlopen(url, timeout=300) as resp:
            return resp.read()
    except (urllib.error.URLError, ValueError):
        return None


def audio_timestamps_broken(path):
    """True if the audio's timestamps bunch up or jump. Some exports label a run of audio frames
    with nearly the same time and then skip ahead; players play the frames in order and sound fine,
    but Instagram follows the timestamps and turns that stretch into garble, then silence."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                          "packet=pts_time", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    times = [float(t) for t in out.split() if t.replace(".", "", 1).replace("-", "", 1).isdigit()]
    steps = [b - a for a, b in zip(times, times[1:])]
    if len(steps) < 10:
        return False
    usual = sorted(steps)[len(steps) // 2]
    return any(step < usual / 4 or step > usual * 2 for step in steps)


def repair_audio(data):
    """A copy of the video with the audio's timestamps rebuilt in playing order, or None if the
    audio is fine (or ffmpeg isn't available). The video stream is copied unchanged."""
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("WARNING  ffmpeg isn't installed, so audio timestamps weren't checked")
        return None
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.mp4", Path(tmp) / "out.mp4"
        src.write_bytes(data)
        if not audio_timestamps_broken(src):
            return None
        result = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-map", "0:a:0",
                                 "-c:v", "copy", "-af", "asetpts=N/SR/TB", "-c:a", "aac", "-b:a", "192k",
                                 "-movflags", "+faststart", str(dst)], capture_output=True, text=True)
        if result.returncode or audio_timestamps_broken(dst):
            print(f"WARNING  couldn't repair the audio timestamps: {result.stderr.strip()[:200]}")
            return None
        print("REPAIRED audio timestamps that would have garbled the sound on Instagram")
        return dst.read_bytes()


def fetch_parts(url):
    """Download the pieces a .parts.json lists and join them into the original video."""
    try:
        with urllib.request.urlopen(url, timeout=60) as resp:
            manifest = json.load(resp)
        chunks = []
        for part in manifest["parts"]:
            with urllib.request.urlopen(urllib.parse.urljoin(url, part), timeout=300) as resp:
                chunks.append(resp.read())
    except (urllib.error.URLError, ValueError, KeyError) as e:
        raise PostError(f"couldn't download the video pieces: {getattr(e, 'reason', e)}") from None
    data = b"".join(chunks)
    if len(data) != manifest.get("size", len(data)):
        raise PostError(f"the video pieces add up to {len(data)} bytes, not {manifest['size']}")
    return data


def load_posts(tz_name):
    """Read posts.csv. Returns (posts, problems). Rows whose id starts with # are skipped."""
    posts, problems, seen = [], [], set()
    if not POSTS_FILE.exists():
        raise SystemExit(f"No posts.csv in {DATA_DIR}. The schedule is in the private instagram-schedule "
                         "repository: clone it and set IG_DATA_DIR to its instagram folder.")
    with POSTS_FILE.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"posts.csv is missing columns: {', '.join(missing)}")
        for line, row in enumerate(reader, start=2):
            row = {k: (v or "").strip() for k, v in row.items() if k}
            post_id = row["id"]
            if not post_id or post_id.startswith("#"):
                continue
            where = f"line {line} ({post_id})"
            if post_id in seen:
                problems.append(f"{where}: duplicate id")
                continue
            seen.add(post_id)
            kind = row["type"].lower() or "post"
            media = [m.strip() for m in row["media"].split("|") if m.strip()]
            try:
                when = parse_time(row["publish_at"], tz_name)
            except ValueError:
                problems.append(f"{where}: publish_at '{row['publish_at']}' is not like 2026-10-25 18:30")
                continue
            if kind not in TYPES:
                problems.append(f"{where}: type must be one of {', '.join(sorted(TYPES))}")
                continue
            if not row["account"]:
                problems.append(f"{where}: account is empty")
                continue
            if any(not (m.startswith("https://") or is_drive(m)) for m in media):
                problems.append(f"{where}: media must be public https:// links (or drive:// videos from the Drive folder)")
                continue
            if any(is_drive(m) and not is_video(m) for m in media):
                problems.append(f"{where}: only videos can come from the Drive folder")
                continue
            if kind == "post" and (len(media) != 1 or is_video(media[0])):
                problems.append(f"{where}: a post needs exactly one image (use reel for a video)")
                continue
            if kind == "carousel" and not 2 <= len(media) <= MAX_CAROUSEL:
                problems.append(f"{where}: a carousel needs 2 to {MAX_CAROUSEL} media links separated by |")
                continue
            if kind == "reel" and (len(media) != 1 or not is_video(media[0])):
                problems.append(f"{where}: a reel needs exactly one .mp4 or .mov video")
                continue
            if kind == "story" and len(media) != 1:
                problems.append(f"{where}: a story needs exactly one image or video")
                continue
            if len(row["caption"]) > 2200:
                problems.append(f"{where}: caption is over Instagram's 2200 characters")
                continue
            collaborators = parse_usernames(row.get("collaborators", ""))
            user_tags = parse_usernames(row.get("user_tags", ""))
            bad = [n for n in collaborators + user_tags if not USERNAME_RE.match(n)]
            if bad:
                problems.append(f"{where}: '{bad[0]}' isn't an Instagram username")
                continue
            if kind == "story" and (collaborators or user_tags):
                problems.append(f"{where}: stories can't have collaborators or tagged people")
                continue
            if len(collaborators) > MAX_COLLABORATORS:
                problems.append(f"{where}: at most {MAX_COLLABORATORS} collaborators")
                continue
            if len(user_tags) > MAX_USER_TAGS:
                problems.append(f"{where}: at most {MAX_USER_TAGS} tagged people")
                continue
            if kind == "carousel" and user_tags and all(is_video(m) for m in media):
                problems.append(f"{where}: people can only be tagged on a carousel's photos, and this one has none")
                continue
            posts.append({**row, "type": kind, "media": media, "when": when, "line": line,
                          "collaborators": collaborators, "user_tags": user_tags})
    return posts, problems


def load_state():
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text())
    else:
        state = {}
    state.setdefault("published", {})
    state.setdefault("failed", {})
    state.setdefault("claims", {})
    return state


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")


# ---------- Graph API ----------

class TempRelease:
    """Puts a file in the temporary 'instagram-upload' release of the repository this runs in (the
    workflow's GITHUB_TOKEN can write releases). With keep=True it stays for KEEP so Instagram can
    come back to it: deleting it as soon as the video was ready, before publishing, left reels with
    garbled, then silent audio in their first seconds. clean_up() removes it later."""
    TAG = "instagram-upload"
    KEEP = timedelta(days=2)

    def __init__(self, data, source_path, keep=True):
        self.data = data
        self.keep = keep
        name = Path(urllib.parse.urlparse(source_path).path).name
        stem = name[: -len(PARTS_SUFFIX)] if name.endswith(PARTS_SUFFIX) else Path(name).stem
        self.name = f"{stem}-{int(time.time())}.mp4"
        self.repo = os.environ.get("GITHUB_REPOSITORY", "")

    def gh(self, *cmd, check=True):
        result = subprocess.run(["gh", *cmd, "--repo", self.repo], capture_output=True, text=True)
        if check and result.returncode:
            raise PostError(f"temporary upload: {result.stderr.strip() or result.stdout.strip()}")
        return result

    def __enter__(self):
        if not self.repo or not os.environ.get("GH_TOKEN"):
            raise PostError("videos over 95 MB can only be posted from the GitHub workflow")
        if self.gh("release", "view", self.TAG, check=False).returncode:
            self.gh("release", "create", self.TAG, "--prerelease", "--title", "Instagram uploads (temporary)",
                    "--notes", "Videos over GitHub's 100 MB file limit wait here while Instagram downloads them. "
                               "The scheduler deletes each one two days later.")
        self.path = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / self.name
        self.path.write_bytes(self.data)
        self.gh("release", "upload", self.TAG, str(self.path), "--clobber")
        return f"https://github.com/{self.repo}/releases/download/{self.TAG}/{self.name}"

    def __exit__(self, *exc):
        if not self.keep:
            self.gh("release", "delete-asset", self.TAG, self.name, "--yes", check=False)
        self.path.unlink(missing_ok=True)

    @classmethod
    def clean_up(cls):
        """Delete temporary videos older than KEEP."""
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        if not repo or not os.environ.get("GH_TOKEN"):
            return
        listing = subprocess.run(["gh", "api", f"repos/{repo}/releases/tags/{cls.TAG}", "--jq",
                                  '.assets[] | [.name, .created_at] | @tsv'], capture_output=True, text=True)
        cutoff = datetime.now(timezone.utc) - cls.KEEP
        for line in listing.stdout.splitlines():
            name, created = line.split("\t")
            if datetime.fromisoformat(created.replace("Z", "+00:00")) < cutoff:
                subprocess.run(["gh", "release", "delete-asset", cls.TAG, name, "--yes", "--repo", repo],
                               capture_output=True)


class Graph:
    def __init__(self, account):
        self.user_id = account["user_id"]
        self.token = account["token"]
        host = "graph.instagram.com" if account["api"] == "instagram" else "graph.facebook.com"
        self.base = f"https://{host}/{GRAPH_VERSION}"

    def call(self, method, path, **params):
        params["access_token"] = self.token
        data = urllib.parse.urlencode(params).encode()
        url = f"{self.base}/{path}"
        if method == "GET":
            req = urllib.request.Request(f"{url}?{data.decode()}")
        else:
            req = urllib.request.Request(url, data=data, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            try:
                err = json.load(e).get("error", {})
                message = err.get("error_user_msg") or err.get("message") or str(e)
            except ValueError:
                message = str(e)
            raise PostError(f"{path.split('/')[-1]}: {message}") from None
        except urllib.error.URLError as e:
            raise PostError(f"network error: {e.reason}") from None

    def container(self, **params):
        return self.call("POST", f"{self.user_id}/media", **params)["id"]

    def video_container(self, url, media_type, **params):
        """A container for a video link. Instagram only downloads videos from a link, and a .parts.json
        video is too big for one GitHub file, so it is joined and put in a temporary release download
        (up to 2 GB) until Instagram has fetched it."""
        data = fetch_parts(url) if is_parts(url) else download(url)
        repaired = repair_audio(data) if data else None
        if not is_parts(url) and not is_drive(url) and not repaired:
            return self.container(media_type=media_type, video_url=url, **params)
        with TempRelease(repaired or data, url) as big_url:
            container = self.container(media_type=media_type, video_url=big_url, **params)
            self.wait_until_ready(container)
        return container

    def wait_until_ready(self, container_id, timeout=600):
        # Videos are processed by Instagram before they can be published; images are usually instant.
        deadline = time.time() + timeout
        while True:
            status = self.call("GET", container_id, fields="status_code,status")
            code = status.get("status_code")
            if code in ("FINISHED", "PUBLISHED") or code is None:
                return
            if code in ("ERROR", "EXPIRED"):
                raise PostError(f"Instagram could not process the media: {status.get('status', code)}")
            if time.time() > deadline:
                raise PostError("Instagram took more than 10 minutes to process the media")
            time.sleep(10)

    def media_container(self, url, video_type="VIDEO", **params):
        if is_video(url):
            return self.video_container(url, video_type, **params)
        return self.container(image_url=url, **params)


def photo_tags(names):
    """Tags for a photo: Instagram needs a spot for each; they go in a row near the bottom."""
    return json.dumps([{"username": n, "x": round((i + 1) / (len(names) + 1), 3), "y": 0.9}
                       for i, n in enumerate(names)])


def create_container(graph, post, collaborators, user_tags):
    caption = post["caption"]
    kind = post["type"]
    media = post["media"]
    people = {"collaborators": json.dumps(collaborators)} if collaborators else {}

    if kind == "post":
        tags = {"user_tags": photo_tags(user_tags)} if user_tags else {}
        return graph.container(image_url=media[0], caption=caption, **people, **tags)
    if kind == "reel":
        tags = {"user_tags": json.dumps([{"username": n} for n in user_tags])} if user_tags else {}
        return graph.video_container(media[0], "REELS", caption=caption, share_to_feed="true", **people, **tags)
    if kind == "story":
        if is_video(media[0]):
            return graph.video_container(media[0], "STORIES")
        return graph.container(image_url=media[0], media_type="STORIES")
    children, tagged = [], False
    for url in media:
        extra = {}
        if user_tags and not tagged and not is_video(url):
            extra, tagged = {"user_tags": photo_tags(user_tags)}, True
        child = graph.media_container(url, is_carousel_item="true", **extra)
        graph.wait_until_ready(child)
        children.append(child)
    return graph.container(media_type="CAROUSEL", children=",".join(children), caption=caption, **people)


def publish(graph, post):
    collaborators, user_tags = post.get("collaborators") or [], post.get("user_tags") or []
    people_error = ""
    try:
        creation = create_container(graph, post, collaborators, user_tags)
    except PostError as e:
        if not (collaborators or user_tags):
            raise
        # Instagram refuses the whole post when it can't invite or tag someone (a private or
        # misspelled account). Post it on time without them and say so, rather than not at all.
        people_error = str(e)
        print(f"WARNING  {post['id']}: Instagram refused the collaborators or tagged people ({e}); posting without them")
        creation = create_container(graph, post, [], [])

    graph.wait_until_ready(creation)
    media_id = graph.call("POST", f"{graph.user_id}/media_publish", creation_id=creation)["id"]

    result = {"media_id": media_id}
    if people_error:
        result["people_error"] = people_error
    try:
        result["permalink"] = graph.call("GET", media_id, fields="permalink").get("permalink", "")
    except PostError:
        pass
    if post["first_comment"]:
        try:
            graph.call("POST", f"{media_id}/comments", message=post["first_comment"])
        except PostError as e:
            result["comment_error"] = str(e)
    return result


# ---------- commands ----------

def cmd_check(args):
    accounts = load_accounts(args.accounts)
    posts, problems = load_posts(args.timezone)
    state = load_state()
    if accounts:
        for p in posts:
            if p["account"] not in accounts:
                problems.append(f"line {p['line']} ({p['id']}): no account named '{p['account']}' "
                                f"(known: {', '.join(sorted(accounts))})")
    now = datetime.now(timezone.utc)
    queued = [p for p in posts if p["id"] not in state["published"]]
    print(f"{len(posts)} posts in posts.csv, {len(state['published'])} already published, {len(queued)} queued.")
    for p in sorted(queued, key=lambda p: p["when"]):
        due = "DUE NOW" if p["when"] <= now else p["when"].astimezone(ZoneInfo(args.timezone)).strftime("%a %d %b %H:%M")
        print(f"  {due:>16}  {p['account']:<20} {p['type']:<8} {p['id']}")
    for post_id, fail in state["failed"].items():
        print(f"  FAILED {fail['attempts']}x  {post_id}: {fail['error']}")
    for problem in problems:
        print(f"  PROBLEM  {problem}")
    return 1 if problems else 0


def publish_due(accounts, posts, state, args):
    """Publish every post that is due now. Returns the number of failures."""
    now = datetime.now(timezone.utc)
    late_limit = timedelta(hours=args.max_late_hours)
    failures = 0
    for post in sorted(posts, key=lambda p: p["when"]):
        post_id = post["id"]
        if post_id in state["published"] or post["when"] > now:
            continue
        fail = state["failed"].get(post_id, {"attempts": 0})
        if fail["attempts"] >= MAX_ATTEMPTS or now < retry_time(fail):
            continue
        label = f"{post['account']} {post['type']} {post_id}"
        if now - post["when"] > late_limit:
            if post_id not in REPORTED_SKIPS:
                REPORTED_SKIPS.add(post_id)
                print(f"SKIP     {label}: more than {args.max_late_hours}h past its time. "
                      f"Give it a new publish_at to post it.")
            continue
        if post["account"] not in accounts:
            if not args.dry_run:
                print(f"ERROR    {label}: no account named '{post['account']}'")
                failures += 1
            else:
                print(f"WOULD    {label} (account not configured)")
            continue
        if args.dry_run:
            print(f"WOULD    {label}")
            continue
        if args.sync:
            # Never trust a checkout taken earlier: another run may have published this meanwhile.
            state = git_sync()
            if post_id in state["published"]:
                continue
            if not claim(post_id):
                print(f"SKIP     {label}: another run is publishing it")
                continue
            state = load_state()
        graph = Graph(accounts[post["account"]])
        try:
            result = find_on_instagram(graph, post)
            if result:
                print(f"FOUND    {label} is already on Instagram; recording it instead of posting again")
            else:
                result = publish(graph, post)
        except PostError as e:
            fail = {"attempts": fail["attempts"] + 1, "error": str(e),
                    "last_try": datetime.now(timezone.utc).isoformat(timespec="minutes")}
            state["failed"][post_id] = fail
            save_state(state)
            print(f"ERROR    {label} (try {fail['attempts']}/{MAX_ATTEMPTS}): {e}")
            failures += 1
            continue
        state["failed"].pop(post_id, None)
        state["published"][post_id] = {
            "account": post["account"],
            "type": post["type"],
            "published_at": datetime.now(timezone.utc).isoformat(timespec="minutes"),
            **result,
        }
        save_state(state)  # saved after every post so a crash never posts twice
        verb = "RECORDED" if result.get("found_existing") else "POSTED  "
        print(f"{verb} {label} {result.get('permalink', result['media_id'])}")
        if "comment_error" in result:
            print(f"WARNING  first comment failed: {result['comment_error']}")
    return failures


def retry_time(fail):
    """A failed post is tried again RETRY_GAP after its last try."""
    if not fail.get("last_try"):
        return datetime.min.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(fail["last_try"]) + RETRY_GAP


def next_due(posts, state):
    """When the next unpublished post (or retry) falls due in the future, or None."""
    now = datetime.now(timezone.utc)
    times = []
    for post in posts:
        if post["id"] in state["published"]:
            continue
        fail = state["failed"].get(post["id"], {"attempts": 0})
        if fail["attempts"] >= MAX_ATTEMPTS:
            continue
        due = max(post["when"], retry_time(fail))
        if due > now:
            times.append(due)
    return min(times, default=None)


def find_on_instagram(graph, post):
    """The account's own recent post with this caption, if one went up in the last day. Guards
    against posting twice when a publish succeeded but its record was lost."""
    caption = post["caption"].strip()
    if not caption or post["type"] == "story":
        return None
    try:
        recent = graph.call("GET", f"{graph.user_id}/media", fields="caption,timestamp,permalink", limit="10")
    except PostError:
        return None
    since = datetime.now(timezone.utc) - timedelta(days=1)
    for media in recent.get("data", []):
        try:
            posted = datetime.strptime(media.get("timestamp", ""), "%Y-%m-%dT%H:%M:%S%z")
        except ValueError:
            continue
        if posted >= since and (media.get("caption") or "").strip() == caption:
            return {"media_id": media["id"], "permalink": media.get("permalink", ""), "found_existing": True}
    return None


def git(*cmd, cwd=None):
    return subprocess.run(["git", *cmd], cwd=cwd or DATA_DIR, capture_output=True, text=True)


def refresh_code():
    """With the schedule in its own repository, also bring this script's checkout up to date, so a
    watching run still notices an updated scheduler and hands over to a fresh run."""
    if DATA_DIR != HERE and git("fetch", "-q", "origin", "main", cwd=HERE).returncode == 0:
        git("reset", "-q", "--hard", "FETCH_HEAD", cwd=HERE)


def merge_states(remote, local):
    """Combine two copies of published.json. The remote copy wins where both have an entry, so the
    first run to push a claim keeps it."""
    published = {**local["published"], **remote["published"]}
    failed = {}
    for key in set(local["failed"]) | set(remote["failed"]):
        if key in published:
            continue
        a, b = local["failed"].get(key), remote["failed"].get(key)
        failed[key] = max((x for x in (a, b) if x), key=lambda f: f.get("attempts", 0))
    cutoff = datetime.now(timezone.utc) - timedelta(days=2)
    claims = {k: v for k, v in {**local["claims"], **remote["claims"]}.items()
              if k not in published and datetime.fromisoformat(v["at"]) > cutoff}
    return {"published": published, "failed": failed, "claims": claims}


def git_sync():
    """Bring the checkout up to date with GitHub (the planner adds posts; other runs record theirs),
    keep this run's published.json entries, and push them. Returns the merged state."""
    local = load_state()
    refresh_code()
    for _ in range(5):
        if git("fetch", "-q", "origin", "main").returncode == 0:
            git("reset", "-q", "--hard", "FETCH_HEAD")
            remote = load_state()
            merged = merge_states(remote, local)
            if merged == remote:
                return merged
            save_state(merged)
            git("add", STATE_FILE.name)
            git("commit", "-qm", "Instagram: record published posts")
            if git("push", "-q", "origin", "HEAD:main").returncode == 0:
                return merged
        time.sleep(3)
    print("WARNING  couldn't sync with GitHub; will try again")
    save_state(local)
    return local


def claim(post_id):
    """Mark a post as being published by this run and push the mark. Only one run can win: a run
    whose push loses the race sees the other run's claim after merging. Returns True if it's ours."""
    state = load_state()
    other = state["claims"].get(post_id)
    now = datetime.now(timezone.utc)
    if other and other["run"] != RUN_ID and now - datetime.fromisoformat(other["at"]) < CLAIM_TTL:
        return False
    state["claims"][post_id] = {"run": RUN_ID, "at": now.isoformat(timespec="seconds")}
    save_state(state)
    return git_sync()["claims"].get(post_id, {}).get("run") == RUN_ID


def cmd_sync(args):
    git_sync()
    return 0


def cmd_run(args):
    accounts = load_accounts(args.accounts)
    posts, problems = load_posts(args.timezone)
    if not accounts and not args.dry_run:
        if not posts:
            print("No accounts or posts yet. Add the IG_ACCOUNTS secret (see instagram/README.md).")
            return 0
        raise SystemExit("No accounts configured. Set the IG_ACCOUNTS secret (see instagram/README.md).")
    for problem in problems:
        print(f"PROBLEM  {problem}")

    # GitHub often starts scheduled runs hours late, so with --watch-hours a run stays up while a
    # post is coming and publishes it on time, re-reading the schedule for new posts as it waits.
    deadline = datetime.now(timezone.utc) + timedelta(hours=args.watch_hours)
    failures = 0
    if args.sync:
        git_sync()
        posts, _ = load_posts(args.timezone)
        TempRelease.clean_up()
    started_code = Path(__file__).read_bytes()
    while True:
        state = load_state()
        failures += publish_due(accounts, posts, state, args)
        if args.sync:
            git_sync()
            if Path(__file__).read_bytes() != started_code:
                # The sync brought a newer scheduler; this run still runs the old one (on 6 Nov a
                # watcher started before carousels went up to 20 skipped a 14-item carousel).
                print("UPDATED  the scheduler changed on GitHub; handing over to a run with the new version")
                chain_next_run(args)
                break
        if args.dry_run or not args.watch_hours:
            break
        upcoming = next_due(posts, load_state())
        now = datetime.now(timezone.utc)
        if upcoming is None or upcoming > now + CHAIN_HORIZON:
            print("DONE     nothing scheduled in the next day" if upcoming else "DONE     nothing else scheduled")
            break
        if upcoming > deadline and now >= deadline:
            # GitHub has gone more than 7 hours without starting a scheduled run, so a run whose watch
            # is over hands over to a fresh one instead of leaving the next post to the cron.
            chain_next_run(args)
            break
        wait = max(5, min(WATCH_POLL.total_seconds(), (min(upcoming, deadline) - now).total_seconds()))
        again = f"{wait / 60:.0f} min" if wait >= 60 else f"{wait:.0f} s"
        print(f"WAITING  next post at {upcoming.astimezone(ZoneInfo(args.timezone)):%d %b %H:%M}; checking again in {again}")
        time.sleep(wait)
        posts, _ = load_posts(args.timezone)
    return 1 if failures else 0


def chain_next_run(args):
    """Start the next publishing run (a workflow_dispatch made with GITHUB_TOKEN does start runs)."""
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if not args.sync or not repo or not os.environ.get("GH_TOKEN"):
        print("DONE     this run's watch is over")
        return
    result = subprocess.run(["gh", "workflow", "run", "instagram-scheduler.yml", "--repo", repo, "--ref", "main",
                             "-f", "mode=publish"], capture_output=True, text=True)
    if result.returncode:
        print(f"WARNING  couldn't start the next run, so the scheduled one will have to: {result.stderr.strip()}")
    else:
        print("HANDOVER this run's watch is over; started the next run to keep watching")


def cmd_verify(args):
    accounts = load_accounts(args.accounts)
    if not accounts:
        raise SystemExit("No accounts configured. Set the IG_ACCOUNTS secret (see instagram/README.md).")
    failed = 0
    for name, acc in accounts.items():
        graph = Graph(acc)
        try:
            username = graph.call("GET", graph.user_id, fields="username").get("username", "?")
            limit = graph.call("GET", f"{graph.user_id}/content_publishing_limit", fields="quota_usage,config")
            usage = (limit.get("data") or [{}])[0]
            total = usage.get("config", {}).get("quota_total", 50)
            print(f"OK       {name}: @{username}, {usage.get('quota_usage', 0)}/{total} posts used in the last 24h")
        except PostError as e:
            print(f"ERROR    {name}: {e}")
            failed += 1
    failed += len(ACCOUNT_PROBLEMS)
    return 1 if failed else 0


def cmd_probe(args):
    """Create a container for a media link and wait for Instagram to process it. Never publishes."""
    accounts = load_accounts(args.accounts)
    name = args.account or next(iter(accounts), None)
    if name not in accounts:
        raise SystemExit(f"No account named '{name}'.")
    graph = Graph(accounts[name])
    url = args.url
    if url.startswith("carousel:"):
        # "carousel:<count>:<image link>": build a carousel of that many copies, without publishing it
        _, count, url = url.split(":", 2)
        try:
            children = [graph.container(image_url=url, is_carousel_item="true") for _ in range(int(count))]
            graph.wait_until_ready(graph.container(media_type="CAROUSEL", children=",".join(children)))
        except PostError as e:
            print(f"REJECTED a {count}-item carousel: {e}")
            return 1
        print(f"OK       Instagram accepted a {count}-item carousel (nothing was published)")
        return 0
    try:
        if is_video(url):
            container = graph.video_container(url, "REELS")
        else:
            container = graph.container(image_url=url)
        graph.wait_until_ready(container)
    except PostError as e:
        print(f"REJECTED {url}: {e}")
        return 1
    print(f"OK       Instagram accepted {url} (nothing was published)")
    return 0


def cmd_media_url(args):
    """Print the link to the video Instagram serves for a published post, to compare with the original."""
    accounts = load_accounts(args.accounts)
    if args.account not in accounts:
        raise SystemExit(f"No account named '{args.account}'.")
    graph = Graph(accounts[args.account])
    try:
        media = graph.call("GET", args.media_id, fields="media_url,permalink,media_type")
    except PostError as e:
        print(f"ERROR    {e}")
        return 1
    print(f"MEDIA    {media.get('permalink', '')} {media.get('media_type', '')}")
    if args.share_minutes and media.get("media_url"):
        # Instagram's CDN links only work from some networks, so offer a copy as a release download.
        with urllib.request.urlopen(media["media_url"], timeout=300) as resp:
            data = resp.read()
        release = TempRelease(data, f"instagram-{args.media_id}{PARTS_SUFFIX}", keep=False)
        with release as link:
            print(f"COPY     {link} (deleted in {args.share_minutes} min)")
            sys.stdout.flush()
            time.sleep(args.share_minutes * 60)
    return 0


def cmd_check_video(args):
    """Check finished videos' audio timing (see instagram/EXPORT-GUIDE.md); with --fix, write repaired copies."""
    bad = 0
    for path in args.files:
        if not audio_timestamps_broken(path):
            print(f"OK       {path}")
            continue
        bad += 1
        if not args.fix:
            print(f"FAULT    {path}: the audio's timestamps bunch up or jump; Instagram would garble and mute "
                  f"that stretch. Re-export it (instagram/EXPORT-GUIDE.md) or run again with --fix.")
            continue
        repaired = repair_audio(Path(path).read_bytes())
        out = Path(path).with_name(Path(path).stem + "-fixed.mp4")
        if repaired:
            out.write_bytes(repaired)
            print(f"FIXED    {path} -> {out}")
        else:
            print(f"ERROR    {path}: couldn't repair it")
    return 1 if bad and not args.fix else 0


def cmd_refresh_tokens(args):
    accounts = load_accounts(args.accounts)
    if not accounts:
        print("No accounts configured yet, nothing to renew.")
        return 0
    failed = []
    for name, acc in accounts.items():
        try:
            if acc["api"] == "instagram":
                url = "https://graph.instagram.com/refresh_access_token?" + urllib.parse.urlencode(
                    {"grant_type": "ig_refresh_token", "access_token": acc["token"]})
            else:
                if not acc.get("app_id") or not acc.get("app_secret"):
                    print(f"SKIP     {name}: facebook accounts need app_id and app_secret to refresh")
                    continue
                url = f"https://graph.facebook.com/{GRAPH_VERSION}/oauth/access_token?" + urllib.parse.urlencode({
                    "grant_type": "fb_exchange_token", "client_id": acc["app_id"],
                    "client_secret": acc["app_secret"], "fb_exchange_token": acc["token"]})
            with urllib.request.urlopen(url, timeout=60) as resp:
                data = json.load(resp)
            acc["token"] = data["access_token"]
            days = int(data.get("expires_in", 0)) // 86400
            print(f"RENEWED  {name}" + (f" (valid {days} more days)" if days else ""))
        except (urllib.error.URLError, KeyError, ValueError) as e:
            print(f"ERROR    {name}: {getattr(e, 'reason', e)}")
            failed.append(name)
    # One file per secret, named after it, so the workflow can save each one back.
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    strip = lambda acc: {k: v for k, v in acc.items() if k != "source"}
    combined = {n: strip(a) for n, a in accounts.items() if a["source"] == "IG_ACCOUNTS"}
    if combined:
        (out / "IG_ACCOUNTS").write_text(json.dumps(combined))
    for name, acc in accounts.items():
        if acc["source"] != "IG_ACCOUNTS":
            (out / acc["source"]).write_text(f"{name} {acc['user_id']} {acc['token']}")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--accounts", help="accounts JSON file (default: IG_ACCOUNTS environment variable)")
    parser.add_argument("--timezone", default=DEFAULT_TZ, help=f"timezone for publish_at without an offset (default {DEFAULT_TZ})")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    sub.add_parser("verify")
    check_video = sub.add_parser("check-video", help="check finished videos for audio timing faults")
    check_video.add_argument("files", nargs="+")
    check_video.add_argument("--fix", action="store_true", help="write a repaired <name>-fixed.mp4 beside each faulty one")
    media_url = sub.add_parser("media-url", help="print the video link Instagram serves for a published post")
    media_url.add_argument("account")
    media_url.add_argument("media_id")
    media_url.add_argument("--share-minutes", type=float, default=10,
                           help="also offer Instagram's copy as a release download for this long")
    sub.add_parser("sync", help="pull the latest schedule and push published.json (used by the workflow)")
    probe = sub.add_parser("probe")
    probe.add_argument("url")
    probe.add_argument("--account", help="account to test with (default: the first one)")
    run = sub.add_parser("run")
    run.add_argument("--dry-run", action="store_true", help="show what would be posted without posting")
    run.add_argument("--max-late-hours", type=float, default=12, help="skip posts more than this many hours late (default 12)")
    run.add_argument("--watch-hours", type=float, default=0,
                     help="keep running this long while posts are coming up, publishing each on time")
    run.add_argument("--sync", action="store_true",
                     help="commit published.json and pull the latest schedule after each round (used by the workflow)")
    refresh = sub.add_parser("refresh-tokens")
    refresh.add_argument("--out-dir", required=True, help="folder to write one file per renewed secret to")
    args = parser.parse_args()
    handler = {"check": cmd_check, "verify": cmd_verify, "sync": cmd_sync, "check-video": cmd_check_video, "media-url": cmd_media_url, "probe": cmd_probe, "run": cmd_run, "refresh-tokens": cmd_refresh_tokens}[args.command]
    sys.exit(handler(args))


if __name__ == "__main__":
    main()
