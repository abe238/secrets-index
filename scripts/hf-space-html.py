#!/usr/bin/env python3
"""Turn the site's HTML into the Hugging Face Space version, in place, for every .html file under DIR.

1. Leave out the shared abediaz.ai nav bar and footer row (between <!-- abe-net:NAME:start --> and
   <!-- abe-net:NAME:end --> markers). secrets-index.abediaz.ai keeps them; the Space does not.
2. Open off-site links in a new tab. The Space shows the site in a sandboxed iframe that may not navigate
   the top window, and GitHub and most other sites refuse to load inside a frame, so a plain click on
   "Source and data on GitHub" showed an error page. Links are also built by assets/app.js after load,
   so a capturing click handler marks each off-site link as it is clicked.
3. Point the footer's "Made by abe238" link at https://abediaz.ai (the live site keeps abediaz.com).
Usage: scripts/hf-space-html.py DIR
"""
import pathlib
import re
import sys

BLOCK = re.compile(r"<!-- abe-net:(css|top|foot):start -->.*?<!-- abe-net:\1:end -->\n?", re.S)
NEW_TAB = (
    "<!-- hf-space:links -->"
    "<script>document.addEventListener('click',function(e){"
    "var a=e.target.closest&&e.target.closest('a[href]');"
    "if(a&&a.origin!==location.origin){a.target='_blank';a.rel='noopener'}},true);</script>\n"
)

MADE_BY = ('Made by <a href="https://abediaz.com">abe238</a>', 'Made by <a href="https://abediaz.ai">abe238</a>')

if len(sys.argv) != 2:
    sys.exit("usage: hf-space-html.py DIR")
for path in sorted(pathlib.Path(sys.argv[1]).rglob("*.html")):
    text = path.read_text(encoding="utf-8")
    out = BLOCK.sub("", text).replace(*MADE_BY)
    if "<!-- hf-space:links -->" not in out and "</body>" in out:
        out = out.replace("</body>", NEW_TAB + "</body>", 1)
    if out != text:
        path.write_text(out, encoding="utf-8")
        print(f"made the Space version of {path}")
