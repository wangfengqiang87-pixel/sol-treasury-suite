#!/usr/bin/env python3
"""Build DAT Watch Agent single-file index.html with embedded snapshot (no API key)."""
import json, pathlib
base = pathlib.Path(__file__).parent
snap = (base / "data/agent-snapshot.json").read_text()
html = (base / "template.html").read_text()
assert "__SNAPSHOT__" in html
out = html.replace("__SNAPSHOT__", snap)
(base / "index.html").write_text(out)
print("built", base / "index.html", len(out))
