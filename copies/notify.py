#!/usr/bin/env python3
"""Sends a Copy Tracker reminder (text on stdin, title as the argument) by the daily assistant's channels:
Gmail (GMAIL_ADDRESS, GMAIL_APP_PASSWORD) and a laptop pop-up (NTFY_TOPIC). The title is printed in the
public run log, so it holds counts only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "assistant"))
import daily_assistant as assistant  # noqa: E402

assistant.BOT = "Copy Tracker"
assistant.BOARD_URL = "https://dikshabhargava31-ops.github.io/claude-and-db/copies/"
as_html = assistant.as_html
assistant.as_html = lambda text: as_html(text).replace(
    '">Open the IPA Ops Board', '" style="display:inline-block;background:#a85f05;color:#fff;padding:11px 20px;'
    'border-radius:8px;text-decoration:none;font-weight:bold">Open Copy Tracker')

if __name__ == "__main__":
    sys.exit(0 if assistant.notify(sys.stdin.read(), False, sys.argv[1]) else 1)
