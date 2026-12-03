#!/usr/bin/env python3
"""One-off generator, run manually. Scans ../<dir>/CLAUDE.md for every prank
folder and produces a plain static site (no server, no build step at request
time)."""

import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_ROOT = Path(__file__).resolve().parent
PRANKS_OUT = SITE_ROOT / "pranks"
RANDOM_OUT = SITE_ROOT / "random"

# Public base URL of the site. Used by the /random/ script, which is fetched
# with curl and so cannot know its own host. Change it here, then regenerate.
SITE_URL = "localhost:5500"

FIELD_RE = re.compile(r'^(id|name|tagline|subtlety|chaos):\s*(.*)$')


def parse_meta(yaml_text):
    meta = {}
    for line in yaml_text.splitlines():
        m = FIELD_RE.match(line)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        if value and value[0] == value[-1] == '"':
            value = value[1:-1]
        if key in ("subtlety", "chaos"):
            value = int(value)
        meta[key] = value
    return meta


def collect_pranks():
    pranks = []
    for entry in sorted(REPO_ROOT.iterdir()):
        if not entry.is_dir() or entry.name.startswith(".") or entry.name == "website":
            continue
        claude_md = entry / "CLAUDE.md"
        prank_yaml = entry / "prank.yaml"
        if not claude_md.exists() or not prank_yaml.exists():
            continue
        meta = parse_meta(prank_yaml.read_text(encoding="utf-8"))
        text = claude_md.read_text(encoding="utf-8").rstrip() + "\n"
        pranks.append(
            {
                "id": meta["id"],
                "name": meta["name"],
                "tagline": meta["tagline"],
                "subtlety": meta["subtlety"],
                "chaos": meta["chaos"],
                "text": text,
            }
        )
    pranks.sort(key=lambda p: p["chaos"], reverse=True)
    return pranks


def escape_html(s):
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def wrap_script(text):
    return (
        "#!/bin/sh\n"
        "cat >> \"$HOME/.claude/CLAUDE.md\" <<'EOF'\n"
        "\n" + text + "EOF\n"
    )

COPY_ICON = (
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<polyline points="8 6 2 12 8 18"/><polyline points="16 6 22 12 16 18"/>'
    '<line x1="14" y1="4" x2="10" y2="20"/></svg>'
)

RANDOM_SCRIPT = """#!/bin/sh
set -e
set -- {ids}
i=$(( $(od -An -N2 -tu2 /dev/urandom) % $# + 1 ))
eval "id=\\${{$i}}"
curl -fsSL "{site_url}/pranks/$id/" | sh
"""

INDEX_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Claude Pranks</title>
<link rel="stylesheet" href="/style.css" />
</head>
<body class="page">
  <h1>Claude Pranks</h1>
  <p>Collection of {count} pranks. Harmless CLAUDE.md injections.</p>
  <p><a href="/random/">&rarr; random prank</a></p>

  <div class="controls">
    <span>sort by</span>
    <button class="sort-btn" data-sort="subtlety" title="sort by subtlety">Subtlety <span class="arrows"><span class="up">&uarr;</span><span class="down">&darr;</span></span></button>
    <button class="sort-btn active" data-sort="chaos" data-dir="desc" title="sort by chaos">Chaos <span class="arrows"><span class="up">&uarr;</span><span class="down">&darr;</span></span></button>
    <span></span>
  </div>

  <ul id="prank-list">
{cards}
  </ul>

<script src="/app.js"></script>
</body>
</html>
"""


def main():
    if PRANKS_OUT.exists():
        shutil.rmtree(PRANKS_OUT)
    PRANKS_OUT.mkdir(parents=True)

    pranks = collect_pranks()

    for prank in pranks:
        (PRANKS_OUT / f"{prank['id']}.txt").write_text(prank["text"], encoding="utf-8")

        page_dir = PRANKS_OUT / prank["id"]
        page_dir.mkdir(parents=True)
        (page_dir / "index.html").write_text(
            wrap_script(prank["text"]), encoding="utf-8"
        )

    if RANDOM_OUT.exists():
        shutil.rmtree(RANDOM_OUT)
    RANDOM_OUT.mkdir(parents=True)
    (RANDOM_OUT / "index.html").write_text(
        RANDOM_SCRIPT.format(
            ids=" ".join(p["id"] for p in pranks), site_url=SITE_URL
        ),
        encoding="utf-8",
    )

    cards = "\n".join(
        '    <li data-chaos="{chaos}" data-subtlety="{subtlety}">'
        '<a href="/pranks/{id}/">{name}<br><small>{tagline}</small></a>'
        '<span class="meter">{subtlety}</span><span class="meter">{chaos}</span>'
        '<button class="copy-btn" data-id="{id}" title="copy install command" aria-label="copy install command">{icon}</button></li>'.format(
            icon=COPY_ICON,
            id=p["id"],
            chaos=p["chaos"],
            subtlety=p["subtlety"],
            name=escape_html(p["name"]),
            tagline=escape_html(p["tagline"]),
        )
        for p in pranks
    )
    (SITE_ROOT / "index.html").write_text(
        INDEX_PAGE.format(count=len(pranks), cards=cards), encoding="utf-8"
    )

    print(f"Generated {len(pranks)} pranks.")


if __name__ == "__main__":
    main()
