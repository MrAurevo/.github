"""Draw the app tree as pictures (profile/img/tree/) and put them in profile/README.md, one link per picture.

GitHub does not allow clickable zones inside one picture, so every line of the tree is its own picture.
The list is scripts/tree.json. The version pictures come from scripts/badges.py.
By hand, after a change in the list: python scripts/tree.py
"""
import base64
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "profile" / "README.md"
OUT = ROOT / "profile" / "img" / "tree"
RAW = "https://raw.githubusercontent.com/MrAurevo/.github/main/profile/img/"
FONT = '"Segoe UI",Ubuntu,Roboto,"Helvetica Neue",sans-serif'
BACK, LINE, TEXT, SOFT, GOLD = "#1a0f18", "#6d4f57", "#f1ebdd", "#c5b9b1", "#f0b45a"


def picture(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
            f"aria-label=\"{escape(label)}\"><style>text{{font-family:{FONT}}}</style>"
            f'<rect width="{width}" height="{height}" fill="{BACK}"/>{body}</svg>\n')


def lines(height, last_folder, last_app=None):
    """The branches on the left. Without last_app: the line of a folder."""
    mid = height / 2
    path = f"M20 0V{mid if last_folder and last_app is None else height}" if not (last_folder and last_app is not None) else ""
    if last_app is None:
        path += f"M20 {mid}H34M46 {mid + 9}V{height}"
    else:
        path += f"M46 0V{mid if last_app else height}M46 {mid}H58"
    return f'<path d="{path}" stroke="{LINE}" stroke-width="1.5" fill="none"/>'


def icon(app, size, height, icons):
    y = (height - size) / 2
    file = icons / f"{app.get('icon', '')}.webp"
    if app.get("icon") and file.exists():
        data = base64.b64encode(file.read_bytes()).decode()
        return f'<image x="64" y="{y}" width="{size}" height="{size}" href="data:image/webp;base64,{data}"/>'
    return f'<text x="{64 + size / 2}" y="{height / 2 + size * .3}" font-size="{size * .8}" text-anchor="middle">{app["emoji"]}</text>'


def tag(name, width, alt):
    return (f'<picture><source media="(max-width: 600px)" srcset="{RAW}{name}-m.svg">'
            f'<img src="{RAW}{name}.svg" width="{width}" align="top" alt="{escape(alt)}"></picture>')


def main():
    icons = ROOT / "scripts" / "icons"
    OUT.mkdir(parents=True, exist_ok=True)
    text = README.read_text(encoding="utf-8")
    blocks = []
    for section in json.loads((ROOT / "scripts" / "tree.json").read_text(encoding="utf-8")):
        html = []
        for f, folder in enumerate(section["folders"]):
            last_folder = f == len(section["folders"]) - 1
            name = f"{section['id']}-{folder['name']}"
            for suffix, width, height, size in (("", 840, 34, 16), ("-m", 420, 40, 17)):
                body = lines(height, last_folder) + (f'<text x="40" y="{height / 2 + 5.5}" font-size="{size}" font-weight="600" fill="{GOLD}">'
                                                     f'{folder["name"]}/</text>')
                (OUT / f"{name}{suffix}.svg").write_text(picture(width, height, body, folder["name"]), encoding="utf-8", newline="\n")
            html.append(f'<a href="{section["site"]}">{tag("tree/" + name, "100%", folder["name"])}</a>')
            for a, app in enumerate(folder["apps"]):
                last_app = a == len(folder["apps"]) - 1
                repo = app["repo"]
                for suffix, width, height, size in (("", 672, 34, 16), ("-m", 336, 40, 18)):
                    body = lines(height, last_folder, last_app) + icon(app, 24, height, icons)
                    body += f'<text x="98" y="{height / 2 + 5.5}" font-size="{size}" font-weight="600" fill="{TEXT}">{escape(app["name"])}</text>'
                    if not suffix:
                        body += f'<text x="250" y="{height / 2 + 5}" font-size="14.5" fill="{SOFT}">{escape(app["text"])}</text>'
                    (OUT / f"{repo}{suffix}.svg").write_text(picture(width, height, body, app["name"]), encoding="utf-8", newline="\n")
                html.append(f'<a href="https://github.com/{app["owner"]}/{repo}">{tag("tree/" + repo, "80%", app["name"] + ": " + app["text"])}</a>')
                html.append(f'<a href="{app["link"]}">{tag(app["badge"], "20%", app["badge_alt"])}</a>')
        blocks.append(f'<h2 id="{section["id"]}">{section["title"]}</h2>')
        pictures = section["pictures"]
        if pictures:
            blocks.append("<p>" + "".join(f'<a href="{x["link"]}"><img src="{RAW}{x["file"]}.webp" width="{100 // len(pictures)}%" align="top" '
                                          f'alt="{escape(x["alt"])}"></a>' for x in pictures) + "</p>")
        blocks.append(f'<details open><summary><b>{section["summary"]}</b></summary><p>{"".join(html)}</p></details>')
    start, end = "<!-- tree -->", "<!-- /tree -->"
    new = re.sub(f"{start}.*?{end}", lambda _: start + "\n\n" + "\n\n".join(blocks) + "\n" + end, text, flags=re.S)
    README.write_text(new, encoding="utf-8", newline="\n")
    print(sum(len(f["apps"]) for s in json.loads((ROOT / "scripts" / "tree.json").read_text(encoding="utf-8")) for f in s["folders"]), "apps")


if __name__ == "__main__":
    main()
