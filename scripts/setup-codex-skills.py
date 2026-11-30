#!/usr/bin/env python3
"""Install Ruu5LP skills and register their daily Codex update check."""

import argparse
import fcntl
import json
import os
import shlex
import shutil
import subprocess
import time
from pathlib import Path

REPOSITORY = "Ruu5LP/skills"
REPOSITORY_URL = f"https://github.com/{REPOSITORY}.git"
SKILLS_CLI = ["npx", "--yes", "skills@1.9.1"]
CODEX_DIR = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
HOOK_DIR = CODEX_DIR / "hooks"
HOOK_SCRIPT = HOOK_DIR / "setup-codex-skills.py"
LOCK_FILE = Path.home() / ".agents/.skill-lock.json"


def install() -> None:
    config_path = CODEX_DIR / "hooks.json"
    config = json.loads(config_path.read_text()) if config_path.exists() else {}
    handlers = config.setdefault("hooks", {}).setdefault("SessionStart", [])
    command = f"python3 {shlex.quote(str(HOOK_SCRIPT))} --check"
    legacy_command = "bash ~/.codex/hooks/update-ruu-skills.sh"
    for group in handlers:
        group["hooks"] = [
            handler for handler in group["hooks"]
            if handler.get("command") not in {command, legacy_command}
        ]
    handlers[:] = [group for group in handlers if group["hooks"]]
    handlers.append({
        "matcher": "^startup$",
        "hooks": [{
            "type": "command",
            "command": command,
            "timeout": 50,
            "statusMessage": "Checking Ruu5LP skills for updates",
        }],
    })

    subprocess.run(
        SKILLS_CLI + ["add", REPOSITORY, "--global", "--agent", "codex", "--skill", "*", "--yes"],
        check=True,
    )
    HOOK_DIR.mkdir(parents=True, exist_ok=True)
    if Path(__file__).resolve() != HOOK_SCRIPT.resolve():
        shutil.copyfile(__file__, HOOK_SCRIPT)
    temporary_config = config_path.with_suffix(".json.new")
    temporary_config.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    temporary_config.replace(config_path)
    print("Codex CLI の /hooks で更新フックを確認し、信頼してください。")


def installed_skills() -> dict[str, str | None]:
    entries = json.loads(LOCK_FILE.read_text())["skills"]
    return {
        name: entry.get("commit")
        for name, entry in entries.items()
        if entry.get("source", "").lower() == REPOSITORY.lower()
    }


def check_for_updates() -> None:
    cache = HOOK_DIR / "ruu-skills-last-check"
    with (HOOK_DIR / "ruu-skills-update.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return

        now = int(time.time())
        try:
            last_check = int(cache.read_text().strip())
        except (FileNotFoundError, ValueError):
            last_check = 0
        if 0 <= now - last_check < 86400:
            return

        installed = installed_skills()
        if not installed:
            return
        cache.write_text(f"{now}\n")
        environment = dict(os.environ, GIT_TERMINAL_PROMPT="0", DISABLE_TELEMETRY="1")
        remote = subprocess.run(
            ["git", "ls-remote", "--exit-code", REPOSITORY_URL, "refs/heads/main"],
            check=True, capture_output=True, text=True, timeout=8, env=environment,
        )
        head = remote.stdout.split()[0]
        outdated = [name for name, commit in installed.items() if commit != head]
        if not outdated:
            return
        with (HOOK_DIR / "ruu-skills-update.log").open("w") as log:
            subprocess.run(
                SKILLS_CLI + ["update", "--global", "--yes", *outdated],
                check=True, stdout=log, stderr=subprocess.STDOUT, timeout=35, env=environment,
            )
        versions = installed_skills()
        if all(versions.get(name) == head for name in outdated):
            print(f"{REPOSITORY} を更新しました。")
        else:
            print(f"{REPOSITORY} の更新結果を確認できませんでした。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Perform the cached update check")
    if parser.parse_args().check:
        try:
            check_for_updates()
        except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError):
            print(f"{REPOSITORY} の更新確認に失敗しました。インストール済みの版で続行します。")
    else:
        install()
