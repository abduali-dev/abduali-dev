#!/usr/bin/env python3
"""Update the GitHub account creation date and elapsed age in README.md."""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USERNAME = "abduali-dev"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- ACCOUNT_AGE_START -->"
END = "<!-- ACCOUNT_AGE_END -->"
API_URL = f"https://api.github.com/users/{USERNAME}"


def fetch_created_at() -> datetime:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "abduali-profile-readme-age-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(API_URL, headers=headers)
    try:
        with urlopen(request, timeout=20) as response:
            data = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach GitHub API: {exc.reason}") from exc

    login = data.get("login", "")
    if login.casefold() != USERNAME.casefold():
        raise RuntimeError(f"Unexpected GitHub API account: {login!r}")

    raw_created_at = data.get("created_at")
    if not isinstance(raw_created_at, str):
        raise RuntimeError("GitHub API response did not contain created_at")

    try:
        created_at = datetime.fromisoformat(raw_created_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise RuntimeError(f"Invalid created_at timestamp: {raw_created_at!r}") from exc

    if created_at.tzinfo is None:
        raise RuntimeError("GitHub API created_at timestamp has no timezone")
    return created_at.astimezone(timezone.utc)


def elapsed_label(created_at: datetime, now: datetime) -> str:
    seconds = int((now - created_at).total_seconds())
    if seconds < 0:
        raise RuntimeError("Account creation timestamp is in the future")
    days, remainder = divmod(seconds, 86_400)
    hours = remainder // 3_600
    day_word = "day" if days == 1 else "days"
    hour_word = "hour" if hours == 1 else "hours"
    return f"{days} {day_word}, {hours} {hour_word}"


def update_readme(created_at: datetime, now: datetime) -> None:
    if not README.is_file():
        raise RuntimeError(f"README.md not found at {README}")

    content = README.read_text(encoding="utf-8")
    if content.count(START) != 1 or content.count(END) != 1:
        raise RuntimeError("README must contain exactly one account-age marker pair")

    joined = created_at.strftime("%d %b %Y at %H:%M UTC")
    age = elapsed_label(created_at, now)
    replacement = (
        f"{START}\n"
        f"**Joined GitHub:** {joined}  \n"
        f"**Account age:** {age}\n\n"
        "<sub>Automatically refreshed hourly by GitHub Actions. "
        "Elapsed time is calculated from GitHub's public `created_at` timestamp (UTC); "
        "it is not coding time.</sub>\n"
        f"{END}"
    )
    updated = re.sub(
        re.escape(START) + r".*?" + re.escape(END),
        lambda _match: replacement,
        content,
        count=1,
        flags=re.DOTALL,
    )
    if updated == content:
        print("Account-age section is already up to date.")
        return

    README.write_text(updated, encoding="utf-8")
    print(f"Updated profile age: joined {joined}; account age {age}.")


def main() -> int:
    try:
        created_at = fetch_created_at()
        update_readme(created_at, datetime.now(timezone.utc))
    except (RuntimeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
