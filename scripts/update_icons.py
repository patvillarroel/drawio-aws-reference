#!/usr/bin/env python3
"""Regenerate reference/resicons.txt from the draw.io source.

The AWS 2026 shape set ships inside draw.io as Sidebar-AWS4.js. This script
pulls that file and extracts every valid resIcon name, so the reference stays
in sync as AWS ships new services and draw.io ships new stencils.

Usage:
    python3 scripts/update_icons.py

Requires network access to raw.githubusercontent.com.
"""

import os
import re
import sys
import urllib.request

URL = ("https://raw.githubusercontent.com/jgraph/drawio/dev/src/main/webapp/"
       "js/diagramly/sidebar/Sidebar-AWS4.js")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "reference", "resicons.txt")
OUT_SHAPES = os.path.join(BASE, "reference", "shapes.txt")


def main():
    print("Fetching %s" % URL)
    try:
        with urllib.request.urlopen(URL, timeout=60) as r:
            source = r.read().decode("utf-8", errors="replace")
    except Exception as exc:
        print("Could not fetch the source: %s" % exc)
        print("Check your network, or download the file manually and point "
              "this script at a local copy.")
        return 1

    # Entries look like:  resIcon=' + gn + '.some_service;
    names = sorted(set(re.findall(r"resIcon=' \+ gn \+ '\.([a-z0-9_]+);", source)))
    groups = sorted(set(re.findall(r"grIcon=' \+ gn \+ '\.([a-z0-9_]+);", source)))
    plain = sorted(set(re.findall(r"createVertexTemplateEntry\(n\d? \+ '([a-z0-9_]+);",
                                  source)))
    plain = [p for p in plain if p not in set(names) and not p.startswith("group")]

    if not names:
        print("Extracted zero names. The upstream file format probably "
              "changed. Inspect the source and adjust the regex.")
        return 1

    previous = set()
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            previous = {l.strip() for l in f if l.strip()}

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(names) + "\n")

    added = sorted(set(names) - previous)
    removed = sorted(previous - set(names))

    print("Wrote %d resIcon names to %s" % (len(names), OUT))
    if added:
        print("  added (%d): %s" % (len(added), ", ".join(added[:20])))
    if removed:
        print("  removed (%d): %s" % (len(removed), ", ".join(removed[:20])))
    if not previous:
        print("  (no previous file to compare against)")
    elif not added and not removed:
        print("  no changes")

    with open(OUT_SHAPES, "w", encoding="utf-8") as f:
        f.write("\n".join(plain) + "\n")
    print("Wrote %d plain shape names to %s" % (len(plain), OUT_SHAPES))

    print()
    print("Group containers found (%d). If this differs from the GRICONS set "
          "in scripts/validate.py and from reference/groups.md, update both:"
          % len(groups))
    for g in groups:
        print("  %s" % g)

    return 0


if __name__ == "__main__":
    sys.exit(main())
