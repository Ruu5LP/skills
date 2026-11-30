#!/usr/bin/env python3
"""Check skill format, local Markdown links, and bundled Bash scripts."""

import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"\]\((?:<([^>\n]+)>|([^\s)]+))")


def check_links(skill: Path) -> list[str]:
    errors = []
    for document in sorted(skill.rglob("*.md")):
        for line_number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
            for match in MARKDOWN_LINK.finditer(line):
                destination = urlsplit(match[1] or match[2])
                if destination.scheme or destination.netloc or not destination.path:
                    continue
                path = unquote(destination.path)
                if not (document.parent / path).exists():
                    errors.append(f"{document.relative_to(ROOT)}:{line_number}: リンク先がありません: {path}")

    return errors


def check_bash(skill: Path) -> list[str]:
    errors = []
    for script in sorted((skill / "scripts").rglob("*")):
        if not script.is_file():
            continue
        content = script.read_bytes()
        shebang = content.partition(b"\n")[0]
        if script.suffix != ".sh" and not (shebang.startswith(b"#!") and b"bash" in shebang):
            continue
        path = script.relative_to(ROOT)
        if b"\r\n" in content:
            errors.append(f"{path}: Bash スクリプトの改行は LF にしてください")
        if subprocess.run(["bash", "-n", str(script)], check=False).returncode:
            errors.append(f"{path}: Bash の構文エラー")

    return errors


def main() -> int:
    if not shutil.which("skills-ref"):
        print("skills-ref がありません。python -m pip install -r scripts/requirements-skills.txt", file=sys.stderr)
        return 1

    skills = sorted(path.parent for path in ROOT.glob("*/SKILL.md"))
    if not skills:
        print("検証対象の SKILL.md が見つかりません", file=sys.stderr)
        return 1

    errors = []
    for skill in skills:
        if subprocess.run(["skills-ref", "validate", str(skill)], check=False).returncode:
            errors.append(f"{skill.name}/SKILL.md: Agent Skills 仕様の検証に失敗")
        errors.extend(check_links(skill))
        errors.extend(check_bash(skill))

    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(skills)} 件を検証し、{len(errors)} 件のエラーを検出しました。")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
