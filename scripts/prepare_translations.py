#!/usr/bin/env python3
"""Prepare translation source files (split work across translators).

Input : data/apis.json (English, produced by parse_readme.py)
Output: translations/source/partN.txt        (main API entries)
        translations/source/part7_mcp.txt    (MCP servers)
        translations/source/part7_apilayer.txt (sponsored APILayer rows)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "apis.json")
OUT = os.path.join(ROOT, "translations", "source")
PARTS = 6

data = json.load(open(SRC, encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)

entries = data["entries"]
counter = 0
for c in data["categories"]:
    for e in c["entries"]:
        e["idx"] = str(counter)
        assert entries[counter]["desc"] == e["desc"], "order mismatch"
        counter += 1
assert counter == len(entries)

# Greedy balanced split by category
cats = []
for c in data["categories"]:
    cats.append([e["idx"] for e in c["entries"]])
buckets = [[] for _ in range(PARTS)]
sizes = [0] * PARTS
for cat_entries in cats:
    j = sizes.index(min(sizes))
    buckets[j].extend(cat_entries)
    sizes[j] += len(cat_entries)

for n, bucket in enumerate(buckets, 1):
    path = os.path.join(OUT, f"part{n}.txt")
    with open(path, "w", encoding="utf-8") as f:
        for idx in bucket:
            e = entries[int(idx)]
            f.write(f"{idx}|{e['cat']}|{e['name']}|{e['desc']}\n")
    print(f"part{n}.txt: {len(bucket)} entries")

with open(os.path.join(OUT, "part7_mcp.txt"), "w", encoding="utf-8") as f:
    for i, m in enumerate(data["mcp"], 1):
        f.write(f"m{i}|{m['name']}|{m['desc']}\n")
print(f"part7_mcp.txt: {len(data['mcp'])} entries")

with open(os.path.join(OUT, "part7_apilayer.txt"), "w", encoding="utf-8") as f:
    for i, a in enumerate(data["apilayer"], 1):
        f.write(f"a{i}|{a['name']}|{a['desc']}\n")
print(f"part7_apilayer.txt: {len(data['apilayer'])} entries")
