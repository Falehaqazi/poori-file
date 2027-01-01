"""What the web page calls. Everything goes in and out as JSON text."""
import json

from .check import PACKAGES, RULES, check
from .words import DOC, sentence

_last = None


def packages(lang):
    return json.dumps([{"code": c, "name": p["name"][lang]} for c, p in PACKAGES.items()])


def needed(code, stage, lang):
    return json.dumps([DOC[d][0 if lang == "hi" else 1] for d, _ in PACKAGES[code][stage]])


def run(pages, code, stage, lang):
    global _last
    _last = check(json.loads(pages), code, stage)
    return show(lang)


def show(lang):
    i = 0 if lang == "hi" else 1
    rows = [{"state": f["state"], "text": sentence(f, lang), "pages": f.get("pages", []) if f["state"] != "ok" else [],
             "rule": RULES["sources"].get(f["source"], "")} for f in _last["findings"]]
    return json.dumps({"rows": rows, "pages": [{"number": p["number"], "clear": p["clear"],
                       "name": DOC[p["kind"]][i] if p["kind"] else None} for p in _last["pages"]]})
