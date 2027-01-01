"""The two made-up files on the web page."""
import random
from datetime import date, timedelta
from pathlib import Path

from evals.make_files import HEAD, ILL, STYLES, draw, spoil

OUT = Path(__file__).parents[1] / "web" / "samples"


def file(name, pack, kinds, who, change, seed):
    r = random.Random(seed)
    a, d = date(2026, 11, 9), date(2026, 11, 13)
    look = {"font": STYLES[0], "date": 0, "hospital": "Sample Hospital A", "doctor": "Dr. A. Sample", "name_label": "Patient Name", "box": False}
    for i, k in enumerate(kinds):
        p = {"kind": k, "who": dict(who), "ill": ILL[pack], "a": a, "d": d, "skip": set(), "head": HEAD[k][0]}
        change(p, a)
        spoil(draw(p, pack, "claim", look, r), r, False).save(OUT / f"{name}{i + 1}.jpg", quality=80)


def gaps(p, a):
    if p["kind"] == "cbc":
        p["who"]["name"] = "Sunita Yadav"
    if p["kind"] == "icp":
        p["skip"].add(a + timedelta(2))
    if p["kind"] == "lft":
        p["skip"].add("reg")


if __name__ == "__main__":
    file("gaps", "MG001A", ["icp", "cbc", "lft", "discharge"], {"name": "Sunita Verma", "age": 42, "sex": "Female"}, gaps, 7)
    file("full", "SG032A", ["icp", "ot_notes", "surgery_photo", "discharge"], {"name": "Ramesh Gupta", "age": 38, "sex": "Male"}, lambda p, a: None, 3)
