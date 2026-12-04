#!/usr/bin/env python3
"""Remove the shared abediaz.ai nav bar and footer row from every .html file under DIR.

The Hugging Face Space shows the leaderboard without them; secrets-index.abediaz.ai keeps them.
The bar sits between <!-- abe-net:NAME:start --> and <!-- abe-net:NAME:end --> markers (css, top, foot).
Usage: scripts/strip-abe-net.py DIR
"""
import pathlib
import re
import sys

BLOCK = re.compile(r"<!-- abe-net:(css|top|foot):start -->.*?<!-- abe-net:\1:end -->\n?", re.S)

if len(sys.argv) != 2:
    sys.exit("usage: strip-abe-net.py DIR")
for path in sorted(pathlib.Path(sys.argv[1]).rglob("*.html")):
    text = path.read_text(encoding="utf-8")
    out = BLOCK.sub("", text)
    if out != text:
        path.write_text(out, encoding="utf-8")
        print(f"removed the abediaz.ai nav from {path}")
