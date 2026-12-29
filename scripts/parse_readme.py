#!/usr/bin/env python3
"""Parse public-apis README.md into structured JSON.

Main entry format: | [Name](url) | Desc | Auth | HTTPS | CORS |
MCP entry format:  | [Name](url) | Desc | Auth | Transport | Install |
APILayer:          | [Name](url) | Desc | [stuff] |
"""
import json
import re
import sys

README = sys.argv[1] if len(sys.argv) > 1 else "README.md"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data.json"

text = open(README, encoding="utf-8").read()
lines = text.split("\n")

def split_row(row):
    """Split a markdown table row into cells."""
    cells = []
    cur = ""
    depth = 0
    for ch in row:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "|" and depth == 0:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    while cells and not cells[0]:
        cells.pop(0)
    while cells and not cells[-1]:
        cells.pop()
    return cells

def parse_link(cell):
    m = re.match(r"^\[([^\]]+)\]\(([^)]+)\)$", cell)
    if m:
        return m.group(1), m.group(2)
    return None, None

categories = []      # ordered list of {name, anchors, entries}
entries = []         # flat list
mcp = []             # mcp servers
apilayer = []        # apilayer sponsored APIs

# --- locate sections ---
idx_index = next(i for i, l in enumerate(lines) if l.strip() == "## Index")
idx_license = next(i for i, l in enumerate(lines) if l.strip() == "## License")

# find category headers between index and license, skipping "APILayer APIs" (line 31 area, before MCP)
sec = []
cur_cat = None
in_mcp = False
mcp_start = next(i for i, l in enumerate(lines) if l.strip() == "## MCP Servers")
mcp_end = next(i for i, l in enumerate(lines[mcp_start+1:], mcp_start+1) if l.startswith("## "))

for i in range(idx_index + 1, idx_license):
    line = lines[i]
    if line.startswith("### "):
        name = line[4:].strip()
        if name == "APILayer APIs":
            continue
        cur_cat = {"name": name, "line": i + 1, "entries": []}
        categories.append(cur_cat)
        continue
    if line.startswith("## "):
        cur_cat = None
        continue
    if not line.startswith("|"):
        continue
    cells = split_row(line)
    if len(cells) < 3:
        continue
    name, url = parse_link(cells[0])
    if not name:
        # header row like | API | Description |...
        continue
    if cells[1].lower() in ("description", "描述") and cells[0].lower() in ("api", "name"):
        continue
    if len(cells) == 5 and cur_cat:
        # main entry: name, desc, auth, https, cors
        e = {
            "cat": cur_cat["name"],
            "name": name,
            "url": url,
            "desc": cells[1],
            "auth": cells[2],
            "https": cells[3],
            "cors": cells[4],
        }
        cur_cat["entries"].append(e)
        entries.append(e)
    elif len(cells) >= 3 and cur_cat:
        # possibly non standard; record raw
        e = {
            "cat": cur_cat["name"],
            "name": name,
            "url": url,
            "desc": cells[1],
            "auth": cells[2],
            "https": cells[3] if len(cells) > 3 else "",
            "cors": cells[4] if len(cells) > 4 else "",
        }
        cur_cat["entries"].append(e)
        entries.append(e)

# MCP servers: rows between MCP heading and next ##
for i in range(mcp_start, mcp_end):
    line = lines[i]
    if not line.startswith("|"):
        continue
    cells = split_row(line)
    if len(cells) < 3:
        continue
    name, url = parse_link(cells[0])
    if not name or cells[1].lower() == "description":
        continue
    mcp.append({
        "name": name,
        "url": url,
        "desc": cells[1],
        "auth": cells[2],
        "transport": cells[3] if len(cells) > 3 else "",
        "install": cells[4] if len(cells) > 4 else "",
    })

# APILayer APIs section: rows after "### APILayer APIs" until next ##
api_start = next(i for i, l in enumerate(lines) if l.strip() == "### APILayer APIs")
api_end = next(i for i, l in enumerate(lines[api_start:], api_start) if l.startswith("## ") and i > api_start)
for i in range(api_start, api_end):
    line = lines[i]
    if not line.startswith("|"):
        continue
    cells = split_row(line)
    if len(cells) < 3:
        continue
    name, url = parse_link(cells[0])
    if not name or cells[1].lower() == "description":
        continue
    apilayer.append({
        "name": name,
        "url": url,
        "desc": cells[1],
        "call": cells[2] if len(cells) > 2 else "",
    })

# parse index anchors
index_entries = []
for i in range(idx_index + 1, min(idx_index + 120, len(lines))):
    m = re.match(r"^\* \[([^\]]+)\]\(#([^)]+)\)", lines[i])
    if m:
        index_entries.append({"name": m.group(1), "anchor": m.group(2)})

data = {
    "categories": categories,
    "entries": entries,
    "mcp": mcp,
    "apilayer": apilayer,
    "index": index_entries,
}
json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# stats
from collections import Counter
cnt = Counter(e["cat"] for e in entries)
print(f"categories={len(categories)} entries={len(entries)} mcp={len(mcp)} apilayer={len(apilayer)} index={len(index_entries)}")
for c, n in cnt.items():
    print(f"  {c}: {n}")
