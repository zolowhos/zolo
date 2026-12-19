#!/usr/bin/env python3
"""Regenerate versions/index.json from the version folders.

Usage:  python add-version.py

Drop a folder named by build number (e.g. versions/1940/) containing any of
exports.txt / structs.txt / metadata.txt / offsets.txt / changelogs.txt,
run this, commit, push.
Manifest / branch / unity are parsed out of offsets.txt's header when present;
'added' is kept if the version was already registered, otherwise set to today.
"""
import json
import os
import re
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
VDIR = os.path.join(HERE, "versions")
IDX = os.path.join(VDIR, "index.json")

def parse_header(path):
    meta = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(1500)
    except OSError:
        return meta
    m = re.search(r"manifest\s+(\d+)", head)
    if m:
        meta["manifest"] = m.group(1)
    m = re.search(r"steam branch\s*\|\s*(\S+)", head)
    if m:
        meta["release"] = m.group(1).capitalize()
    m = re.search(r"unity version\s*\|\s*(.+)", head)
    if m:
        meta["unity"] = m.group(1).strip()
    return meta

def main():
    old = {}
    if os.path.exists(IDX):
        with open(IDX, encoding="utf-8") as f:
            for v in json.load(f).get("versions", []):
                old[v["build"]] = v

    versions = []
    for name in sorted(os.listdir(VDIR), key=lambda x: -int(x) if x.isdigit() else 0):
        full = os.path.join(VDIR, name)
        if not os.path.isdir(full) or not name.isdigit():
            continue
        entry = {
            "build": name,
            "manifest": "",
            "release": "",
            "added": datetime.now().strftime("%m/%d/%y"),
            "unity": "",
        }
        entry.update({k: v for k, v in parse_header(os.path.join(full, "offsets.txt")).items() if v})
        if name in old:
            for k in ("manifest", "release", "unity"):
                if not entry[k]:
                    entry[k] = old[name].get(k, "")
            entry["added"] = old[name].get("added", entry["added"])
        versions.append(entry)

    versions.sort(key=lambda v: -int(v["build"]))
    with open(IDX, "w", encoding="utf-8") as f:
        json.dump({"versions": versions}, f, indent=2)
        f.write("\n")
    print(f"index.json: {len(versions)} version(s): " + ", ".join(v['build'] for v in versions))

if __name__ == "__main__":
    main()
