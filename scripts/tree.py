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


# The buttons at the top. Drawn in a 20 x 20 square; "currentColor" is the gold of the button.
MENU_ICONS = {
    "ai": '<path d="M9 2.5 10.9 8.1 16.5 10 10.9 11.9 9 17.5 7.1 11.9 1.5 10 7.1 8.1Z" fill="currentColor"/>'
          '<path d="M16 1.5 16.8 3.7 19 4.5 16.8 5.3 16 7.5 15.2 5.3 13 4.5 15.2 3.7Z" fill="currentColor"/>',
    "windows": '<path d="M2 2H9.4V9.4H2ZM10.6 2H18V9.4H10.6ZM2 10.6H9.4V18H2ZM10.6 10.6H18V18H10.6Z" fill="currentColor"/>',
    "linux": '<rect x="1.5" y="3" width="17" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.7"/>'
             '<path d="M5 7.5 7.8 10 5 12.5M10 12.8H14.5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    "self-hosted": '<path d="M4 2.5H16A2 2 0 0 1 18 4.5V7A2 2 0 0 1 16 9H4A2 2 0 0 1 2 7V4.5A2 2 0 0 1 4 2.5ZM4 11H16A2 2 0 0 1 18 13V15.5A2 2 0 0 1 '
                   '16 17.5H4A2 2 0 0 1 2 15.5V13A2 2 0 0 1 4 11Z" fill="none" stroke="currentColor" stroke-width="1.7"/>'
                   '<path d="M5.5 5.75H5.6M5.5 14.25H5.6M9 5.75H14.5M9 14.25H14.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "private": '<rect x="3.5" y="8.5" width="13" height="9" rx="2" fill="currentColor"/>'
               '<path d="M6.5 8.5V6A3.5 3.5 0 0 1 13.5 6V8.5" fill="none" stroke="currentColor" stroke-width="1.8"/>',
}


def menu_button(folder, name, title, link):
    """Write one button of the menu and return its link. The space around it is part of the picture."""
    width, height = 150, 50
    text = {"AI": 17, "Linux": 41, "Private": 52, "Windows": 66, "Self-hosted": 84}.get(title, len(title) * 8)
    x = (width - 28 - text) / 2
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title)}">'
           f'<defs><linearGradient id="b" x2="0" y2="1"><stop stop-color="#3a1f2b"/><stop offset="1" stop-color="{BACK}"/></linearGradient>'
           f'<linearGradient id="l" x2="0" y2="1"><stop stop-color="{GOLD}"/><stop offset="1" stop-color="#8a5a35"/></linearGradient></defs>'
           f'<rect x="5" y="5" width="{width - 10}" height="{height - 10}" rx="12" fill="url(#b)" stroke="url(#l)" stroke-width="1.5"/>'
           f'<g transform="translate({x} 15)" color="{GOLD}">{MENU_ICONS[name]}</g>'
           f'<text x="{x + 28}" y="30.5" font-family="{escape(FONT)}" font-size="16" font-weight="600" fill="{TEXT}">{escape(title)}</text></svg>\n')
    (folder / f"menu-{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
    return f'<a href="{link}"><img src="{RAW}{folder.name}/menu-{name}.svg" width="{width}" alt="{escape(title)}"></a>'


def main():
    icons = ROOT / "scripts" / "icons"
    OUT.mkdir(parents=True, exist_ok=True)
    text = README.read_text(encoding="utf-8")
    blocks, menu = [], []
    for section in json.loads((ROOT / "scripts" / "tree.json").read_text(encoding="utf-8")):
        html = []
        menu.append(menu_button(OUT, section["id"], section["title"], f"https://github.com/MrAurevo#user-content-{section['id']}"))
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
                page = app.get("page", f'https://github.com/{app["owner"]}/{repo}')  # a web tool opens directly
                html.append(f'<a href="{page}">{tag("tree/" + repo, "80%", app["name"] + ": " + app["text"])}</a>')
                html.append(f'<a href="{app["link"]}">{tag(app["badge"], "20%", app["badge_alt"])}</a>')
        blocks.append(f'<h2 id="{section["id"]}">{section["title"]}</h2>')
        pictures = section["pictures"]
        if pictures:
            blocks.append("<p>" + "".join(f'<a href="{x["link"]}"><img src="{RAW}{x["file"]}.webp" width="{100 // len(pictures)}%" align="top" '
                                          f'alt="{escape(x["alt"])}"></a>' for x in pictures) + "</p>")
        blocks.append(f'<details open><summary><b>{section["summary"]}</b></summary><p>{"".join(html)}</p></details>')
    start, end = "<!-- tree -->", "<!-- /tree -->"
    new = re.sub(f"{start}.*?{end}", lambda _: start + "\n\n" + "\n\n".join(blocks) + "\n" + end, text, flags=re.S)
    new = re.sub("<!-- menu -->.*?<!-- /menu -->", lambda _: f'<!-- menu -->\n<p align="center">{"".join(menu)}</p>\n<!-- /menu -->', new, flags=re.S)
    README.write_text(new, encoding="utf-8", newline="\n")
    print(sum(len(f["apps"]) for s in json.loads((ROOT / "scripts" / "tree.json").read_text(encoding="utf-8")) for f in s["folders"]), "apps")


if __name__ == "__main__":
    main()
