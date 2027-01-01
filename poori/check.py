"""The rules. Every finding is one of: ok, fix, look (a person has to decide).

Two promises:
1. Nothing is called missing while a page in the file could not be read. It becomes "look".
2. The tool never says that a claim will be approved, and never writes into a record.
"""
import json
from datetime import timedelta
from pathlib import Path

from .pages import PHOTOS, REPORTS, read_page

RULES = json.loads((Path(__file__).parent / "rules.json").read_text())
PACKAGES = RULES["packages"]


def finding(state, code, source=None, **info):
    return {"state": state, "code": code, "source": source, **info}


def nums(pages):
    return [p["number"] for p in pages]


def check(raw_pages, package, stage="claim"):
    pack = PACKAGES[package]
    pages = [read_page(looks, i + 1) for i, looks in enumerate(raw_pages)]
    unknown = [p for p in pages if p["kind"] is None or (p["kind"] == "other" and not p["clear"])]
    known = [p for p in pages if p["kind"] not in (None, "other")]
    out = []

    # 1. Is every paper there?
    for need, source in pack[stage]:
        have = [p for p in known if p["kind"] == need or (need == "any_report" and p["kind"] in REPORTS)]
        if have:
            state = "look" if need in PHOTOS else "ok"
            out.append(finding(state, "photo" if need in PHOTOS else "have", source, doc=need, pages=nums(have)))
        elif unknown:
            out.append(finding("look", "maybe_missing", source, doc=need, pages=nums(unknown)))
        else:
            out.append(finding("fix", "missing", source, doc=need))

    for p in pages:
        if p["kind"] is None:
            out.append(finding("look", "unknown_page", pages=[p["number"]]))
        elif p["kind"] != "other" and not p["clear"] and p["kind"] not in PHOTOS:
            out.append(finding("look", "unclear_page", doc=p["kind"], pages=[p["number"]]))

    # 2. Is it the same person on every page?
    out += same_person(pages, known)

    # 3. Does the illness match the package?
    told = [p for p in known if p["diagnosis_seen"]]
    match = [p for p in told if any(w in d for d in p["diagnoses"] for w in pack["diagnosis"])]
    wrong = [p for p in told if p not in match and p["diagnosis"] and p["clear"]]
    if wrong:
        out.append(finding("fix", "diagnosis", "NHA", pages=nums(wrong), said=wrong[0]["diagnosis"]))
    elif match and len(match) == len(told):
        out.append(finding("ok", "diagnosis_ok", "NHA", pages=nums(match)))
    else:
        out.append(finding("look", "diagnosis_unread", "NHA", pages=nums([p for p in told if p not in match])))

    # 4. Reports need the signatory's registration number.
    for p in known:
        if p["kind"] in REPORTS and not p["reg_no"]:
            out.append(finding("fix" if p["clear"] else "look", "no_reg", "NHA", doc=p["kind"], pages=[p["number"]]))

    # 5. What each paper has to contain.
    for p in known:
        n = [p["number"]]
        if p["kind"] == "discharge":
            gaps = [s for s in ("complaints", "investigations", "treatment_given", "advice") if s not in p["sections"]]
            for s in gaps:
                out.append(finding("fix" if p["clear"] else "look", "discharge_gap", "NHA", part=s, pages=n))
        if p["kind"] == "dialysis_chart":
            for part in ("pre_vitals", "post_vitals"):
                if not p[part]:
                    out.append(finding("fix" if p["clear"] else "look", part, "KL22", pages=n))
        if p["kind"] in ("icp", "treatment") and p["continue_all"]:
            out.append(finding("fix", "continue_all", "KLO", pages=n))
        if package == "ER003A" and stage == "claim" and p["kind"] == "clinical_notes" and not p["doses"]:
            out.append(finding("fix" if p["clear"] else "look", "doses", "HP", pages=n))

    if stage == "claim":
        out += every_day(known, unknown)
    order = {"fix": 0, "look": 1, "ok": 2}
    out.sort(key=lambda f: order[f["state"]])
    return {"package": package, "stage": stage, "findings": out,
            "pages": [{"number": p["number"], "kind": p["kind"], "clear": p["clear"]} for p in pages]}


def same_person(pages, known):
    out = []
    named = [p for p in pages if p["kind"] != "other"]
    for key in ("name", "age", "sex"):
        sure = [p for p in named if p[key] is not None]
        if len(sure) < 2:
            out.append(finding("look", key + "_unread", "NHA", pages=nums(named)))
            continue
        values = {}
        for p in sure:
            values.setdefault(p[key], []).append(p)
        usual = max(values, key=lambda v: len(values[v]))
        odd = [p for p in sure if p[key] != usual]
        blank = [p for p in named if p[key] is None and (p[key + "_seen"] or p in known)]
        rivals = [v for v in values if len(values[v]) == len(values[usual])]
        if len(rivals) > 1:         # an even split: say that the pages differ, do not guess which is right
            out.append(finding("fix", key + "_split", "NHA", pages=nums(odd + values[usual]), values=[str(v) for v in values]))
            odd = [p for p in odd if p[key] not in rivals]
        for p in odd:
            out.append(finding("fix" if p["clear"] else "look", key + "_differs", "NHA", pages=[p["number"]],
                               here=str(p[key]), usual=str(usual)))
        if blank:
            out.append(finding("look", key + "_unread", "NHA", pages=nums(blank)))
        elif len(values) == 1:
            out.append(finding("ok", key + "_same", "NHA", usual=str(usual), pages=nums(sure)))
    return out


def every_day(known, unknown):
    """One dated note for every full day in the hospital, and the last day to send the claim."""
    out = []
    start = {p["admitted"] for p in known if p["admitted"]}
    end = {p["discharged"] for p in known if p["discharged"]}
    if len(start) != 1 or len(end) != 1:
        state = "fix" if len(start) > 1 or len(end) > 1 else "look"
        return [finding(state, "stay_dates", "NHA", admitted=sorted(map(str, start)), discharged=sorted(map(str, end)),
                        pages=nums([p for p in known if p["admitted_seen"] or p["discharged_seen"]]))]
    a, d = start.pop(), end.pop()
    if d < a:
        return [finding("fix", "stay_dates", "NHA", admitted=[str(a)], discharged=[str(d)], pages=[])]
    notes = [p for p in known if p["kind"] == "icp"]
    if notes:
        maybe = set().union(*(p["dates"] for p in notes))
        days = [a + timedelta(i) for i in range((d - a).days + 1)]
        # the first and last day are covered by the admission notes and the discharge summary
        gaps = [x for x in days[1:-1] if x not in maybe]
        sure = all(p["clear"] for p in notes) and not unknown
        for g in gaps if sure else gaps[:1]:
            out.append(finding("fix" if sure else "look", "day_missing" if sure else "days_unread", "NHA", day=str(g), pages=nums(notes)))
        if not gaps and len(days) > 2:
            out.append(finding("ok", "days_ok", "NHA", pages=nums(notes)))
    out.append(finding("ok", "send_by", "NHA", day=str(d + timedelta(7))))
    return out
