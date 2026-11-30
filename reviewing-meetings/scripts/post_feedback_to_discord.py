#!/usr/bin/env python3
"""Post a meeting feedback Markdown file to Discord without summarizing it."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

MAX_CONTENT_LENGTH = 2000
RETRY_LIMIT = 3
ALLOWED_HOSTS = {"discord.com", "discordapp.com"}

def split_markdown(text: str) -> list[str]:
    chunks = []
    remaining = text
    while len(remaining) > MAX_CONTENT_LENGTH:
        newline = chr(10)
        cuts = [
            remaining.rfind(newline + "### ", 0, MAX_CONTENT_LENGTH + 1),
            remaining.rfind(newline + "## ", 0, MAX_CONTENT_LENGTH + 1),
            remaining.rfind(newline + "# ", 0, MAX_CONTENT_LENGTH + 1),
            remaining.rfind(newline + newline, 0, MAX_CONTENT_LENGTH + 1),
            remaining.rfind(newline, 0, MAX_CONTENT_LENGTH + 1),
        ]
        cut = next((candidate for candidate in cuts if candidate > 0), MAX_CONTENT_LENGTH)
        chunks.append(remaining[:cut])
        remaining = remaining[cut:]
    if remaining:
        chunks.append(remaining)
    return chunks

def validate_webhook_url(webhook_url: str) -> None:
    parsed = urllib.parse.urlparse(webhook_url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("DISCORD_WEBHOOK_URL must be an HTTPS Discord webhook URL")

def post(webhook_url: str, content: str) -> None:
    payload = json.dumps({"content": content}, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(webhook_url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    for attempt in range(RETRY_LIMIT):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status not in (200, 204):
                    raise RuntimeError(f"Discord returned HTTP {response.status}")
                return
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == RETRY_LIMIT - 1:
                body = error.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"Discord returned HTTP {error.code}: {body}") from error
            time.sleep(float(error.headers.get("Retry-After", "1")))
        except urllib.error.URLError as error:
            if attempt == RETRY_LIMIT - 1:
                raise RuntimeError(f"Discord request failed: {error}") from error
            time.sleep(2**attempt)

def main() -> int:
    parser = argparse.ArgumentParser(description="Post meeting feedback to Discord without summarizing it.")
    parser.add_argument("markdown_file", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="Split and validate without sending.")
    args = parser.parse_args()
    if not args.markdown_file.is_file():
        print(f"Feedback file not found: {args.markdown_file}", file=sys.stderr)
        return 2
    chunks = split_markdown(args.markdown_file.read_text(encoding="utf-8"))
    if not chunks:
        print(f"Feedback file is empty: {args.markdown_file}", file=sys.stderr)
        return 2
    if args.dry_run:
        print(f"Would post {len(chunks)} chunk(s) without changing the content")
        print("Chunk sizes: " + ", ".join(str(len(chunk)) for chunk in chunks))
        return 0
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        print("DISCORD_WEBHOOK_URL is not set", file=sys.stderr)
        return 2
    try:
        validate_webhook_url(webhook_url)
        for index, chunk in enumerate(chunks):
            post(webhook_url, chunk)
            print(f"Posted chunk {index + 1}/{len(chunks)} ({len(chunk)} characters)")
            if index < len(chunks) - 1:
                time.sleep(0.5)
    except (RuntimeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())