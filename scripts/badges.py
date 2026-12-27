"""Write one small picture per app with its latest version (profile/img/badges/<repository>.svg).

The list of apps is read from profile/README.md. If GitHub does not answer for an app, its old picture stays.
Run by .github/workflows/badges.yml every day, or by hand: python scripts/badges.py
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "profile" / "README.md"
OUT = ROOT / "profile" / "img" / "badges"
API = os.environ.get("BADGES_API", "https://api.github.com")


def latest(owner, repo):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "badges"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(f"{API}/repos/{owner}/{repo}/releases/latest", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as answer:
        tag = json.load(answer)["tag_name"]
    tag = re.sub(r"^[a-z-]+-(?=v\d)", "", tag)  # "crypto-tracker-v2.31.1" gives "v2.31.1"
    if not re.fullmatch(r"v?\d+(\.\d+){1,3}", tag):
        raise ValueError("unexpected version name")
    return "v" + tag.lstrip("v")


def svg(text, width=168, height=34):
    """The right end of a line of the tree (see tree.py): a gold label on the same background."""
    x = (width - 64) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{text}">'
            f'<rect width="{width}" height="{height}" fill="#1a0f18"/><rect x="{x}" y="{height / 2 - 11}" width="64" height="22" rx="11" fill="#f0b45a"/>'
            f'<text x="{width / 2}" y="{height / 2 + 4.5}" fill="#1c1009" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="12" '
            f'text-anchor="middle">{text}</text></svg>\n')


def write(path, text):
    path.write_text(svg(text), encoding="utf-8", newline="\n")
    path.with_name(path.stem + "-m.svg").write_text(svg(text, 84, 40), encoding="utf-8", newline="\n")


def main():
    # Each picture sits inside the link to its releases, which also gives the account (MrAurevo or Mr-Aurevo-X).
    link = r'github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)/releases/latest"><picture><source [^>]*img/badges/\2-m\.svg"'
    repos = sorted(set(re.findall(link, README.read_text(encoding="utf-8"))))
    OUT.mkdir(parents=True, exist_ok=True)
    kept = 0
    for owner, repo in repos:
        path = OUT / f"{repo}.svg"
        try:
            write(path, latest(owner, repo))
        except Exception as error:
            kept += 1
            print(f"{repo}: kept the old picture ({type(error).__name__})")
            if not path.exists():
                write(path, "release")
    print(f"{len(repos)} apps, {kept} not updated")
    return 1 if repos and kept == len(repos) else 0


if __name__ == "__main__":
    sys.exit(main())
