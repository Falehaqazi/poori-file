"""python -m evals.run NAME FIRST COUNT : make files, check them, compare with the answer key."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from evals.make_files import make
from poori.check import PACKAGES, check
from poori.pages import TITLES, plain
from poori.photo import looks

ROOT = Path(__file__).parents[1]


def ticks(raw, need):
    """The usual document checklist: is the name of the paper anywhere in the file?"""
    names = [n for k in (["cbc", "esr", "smear", "lft", "kft", "ns1"] if need == "any_report" else [need]) for n in TITLES[k]]
    text = " ".join(plain(" ".join(w["text"] for w in line)) for page in raw for line in page[0])
    return any(n in text for n in names)


def matches(m, f):
    if m["kind"] == "missing":
        return f["code"] in ("missing", "maybe_missing") and f["doc"] == m["doc"]
    codes = {"name": ("name_differs", "name_split", "name_unread"), "age": ("age_differs", "age_split", "age_unread"), "diagnosis": ("diagnosis", "diagnosis_unread"),
             "day_missing": ("day_missing", "days_unread", "stay_dates")}.get(m["kind"], (m["kind"],))
    if f["code"] not in codes:
        return False
    if m["kind"] == "discharge_gap":
        return f["part"] == m["part"]
    if m["kind"] == "day_missing":
        return f.get("day") == m["day"] or f["code"] in ("stay_dates", "days_unread")
    return not f.get("pages") or m["page"] in f["pages"]


def one(seed):
    truth, images = make(seed)
    raw = [looks(im) for im in images]
    res = check(raw, truth["package"], truth["stage"])
    found = res["findings"]
    rows = []
    unread = {i + 1 for i, p in enumerate(res["pages"]) if p["kind"] is None}
    for m in truth["mistakes"]:
        hit = [f for f in found if matches(m, f)]
        state = "fix" if any(f["state"] == "fix" for f in hit) else "look" if any(f["state"] == "look" for f in hit) else "silent"
        if state == "silent" and m.get("page") in unread:
            state = "look"          # the page itself is shown as "could not read, please look"
        rows.append({**m, "state": state, "ticks": (None if m["kind"] != "missing" else not ticks(raw, m["doc"]))})
    false = [f for f in found if f["state"] == "fix" and not any(matches(m, f) for m in truth["mistakes"])]
    needed = [k for k, _ in PACKAGES[truth["package"]][truth["stage"]]]
    lost = {m["doc"] for m in truth["mistakes"] if m["kind"] == "missing"}
    wrongly = [k for k in needed if k not in lost and not ticks(raw, k)]
    return {"checklist_wrongly_missing": wrongly, "truth": truth, "mistakes": rows, "false": false, "look": [f for f in found if f["state"] == "look"], "pages": res["pages"]}


def summary(res):
    m = [x for r in res for x in r["mistakes"]]
    n = lambda s: sum(x["state"] == s for x in m)
    kinds = {}
    for x in m:
        kinds.setdefault(x["kind"], [0, 0, 0])[["fix", "look", "silent"].index(x["state"])] += 1
    clean = [r for r in res if not r["truth"]["mistakes"]]
    miss = [x for x in m if x["kind"] == "missing"]
    pages = [(t["kind"], p["kind"]) for r in res for t, p in zip(r["truth"]["pages"], r["pages"])]
    return {"files": len(res), "pages": len(pages), "mistakes": len(m), "named_exactly": n("fix"), "sent_to_a_person": n("look"), "missed_silently": n("silent"),
            "false_alarms": sum(len(r["false"]) for r in res), "files_with_false_alarm": sum(bool(r["false"]) for r in res),
            "clean_files": len(clean), "clean_files_with_false_alarm": sum(bool(r["false"]) for r in clean),
            "look_items_per_file": round(sum(len([f for f in r["look"] if f["code"] != "photo"]) for r in res) / len(res), 2),
            "pages_named_wrong": sum(b is not None and a != b for a, b in pages), "pages_not_recognised": sum(b is None for a, b in pages),
            "missing_papers": len(miss), "missing_papers_simple_checklist_caught": sum(bool(x["ticks"]) for x in miss), "simple_checklist_called_missing_but_there": sum(len(r["checklist_wrongly_missing"]) for r in res), "by_kind_fix_look_silent": kinds}


if __name__ == "__main__":
    name, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(one, range(first, first + count)))
    s = summary(res)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / f"{name}.json").write_text(json.dumps({"summary": s, "files": res}, indent=1, default=str))
    print(json.dumps(s, indent=1))
    for r in res:
        for x in r["mistakes"]:
            if x["state"] == "silent":
                print("SILENT", r["truth"]["seed"], r["truth"]["package"], {k: v for k, v in x.items() if k != "ticks"})
        for f in r["false"]:
            print("FALSE", r["truth"]["seed"], r["truth"]["package"], f)
