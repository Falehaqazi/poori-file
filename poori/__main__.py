"""python -m poori MG001A claim page1.jpg page2.jpg ... [--english]"""
import sys

from PIL import Image

from .check import PACKAGES, check
from .photo import looks
from .words import sentence

args = [a for a in sys.argv[1:] if a != "--english"]
if len(args) < 3 or args[0] not in PACKAGES or args[1] not in ("claim", "preauth"):
    sys.exit(__doc__ + "\nPackages: " + ", ".join(f"{c} ({p['name']['en']})" for c, p in PACKAGES.items()))
lang = "en" if "--english" in sys.argv else "hi"
result = check([looks(Image.open(p)) for p in args[2:]], args[0], args[1])
for f in result["findings"]:
    print({"fix": "[FIX] ", "look": "[LOOK]", "ok": "[OK]  "}[f["state"]], sentence(f, lang))
