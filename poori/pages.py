"""What is this page, and what does it say about the patient?

A page arrives as two readings of the same photo. Each reading is a list of lines,
each line a list of {"text", "conf"}. A fact counts only when both readings agree on it.
"""
import re
from datetime import date
from difflib import SequenceMatcher

# The heading of a page, in the wordings hospitals use.
TITLES = {
    "clinical_notes": ["clinical notes", "admission notes", "admission note", "history and examination", "case history", "initial assessment"],
    "icp": ["indoor case papers", "indoor case paper", "daily progress notes", "progress notes", "ipd case sheet", "bed head ticket", "doctors daily notes"],
    "treatment": ["treatment chart", "treatment sheet", "treatment details", "medication chart", "drug chart", "medicine administration record"],
    "discharge": ["discharge summary", "discharge card", "discharge certificate", "day care summary"],
    "dialysis_chart": ["dialysis chart", "haemodialysis chart", "hemodialysis chart", "dialysis record", "haemodialysis record", "hemodialysis record", "dialysis flow sheet"],
    "cbc": ["complete blood count", "haemogram", "hemogram", "cbc report", "complete haemogram"],
    "esr": ["erythrocyte sedimentation rate", "esr report"],
    "smear": ["peripheral smear", "peripheral blood film", "peripheral blood smear"],
    "lft": ["liver function test", "liver function tests", "lft report"],
    "kft": ["kidney function test", "renal function test", "kft report", "rft report"],
    "ns1": ["dengue ns1 antigen", "ns1 antigen", "dengue ns1", "dengue serology"],
    "ot_notes": ["operation notes", "operative notes", "operation note", "ot notes", "surgery notes", "procedure notes"],
    "surgery_photo": ["intra operative photograph", "photograph during surgery", "intraoperative photo", "operation photograph"],
    "bite_photo": ["photograph of bite", "clinical photograph of bite", "bite wound photograph", "wound photograph"],
    "proctoscopy": ["proctoscopy report", "proctoscopy findings", "proctoscopy"],
    "vaccine_bill": ["vaccine invoice", "vaccine bill", "pharmacy invoice vaccine", "anti rabies vaccine invoice"],
    "acknowledgement": ["patient acknowledgement", "beneficiary acknowledgement", "beneficiary declaration", "patient declaration"],
    "other": ["hospital bill", "final bill", "consent form", "general consent", "identity card", "ayushman card", "prescription", "referral letter", "diet chart"],
}
REPORTS = ("cbc", "esr", "smear", "lft", "kft", "ns1", "proctoscopy")
PHOTOS = ("surgery_photo", "bite_photo")

SECTIONS = {  # what the discharge summary has to cover (NHA manual, audit checklist)
    "complaints": ["complaint", "presenting", "history"],
    "investigations": ["investigation", "lab findings", "reports"],
    "treatment_given": ["treatment given", "course in hospital", "course during", "hospital course", "management"],
    "advice": ["advice", "advised", "follow up", "follow-up", "medicines at discharge"],
}
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}


def plain(s):
    return re.sub(r"[^a-z0-9 ]+", " ", s.lower()).replace("  ", " ").strip()


def alike(a, b):
    return SequenceMatcher(None, a, b).ratio()


def text_lines(look):
    return [" ".join(w["text"] for w in line) for line in look]


def heading(lines):
    """(kind, how sure) from the first short line near the top that is a known heading.
    Every word has to match, so "receipt by patient" is not taken for "treatment"."""
    best = (None, 0.0)
    for i, line in enumerate(lines[:12]):
        words = plain(line).split()
        if not words or len(words) > 8 or ":" in line:
            continue
        for kind, names in TITLES.items():
            for name in names:
                want = name.split()
                for k in range(len(words) - len(want) + 1):
                    each = [alike(x, y) for x, y in zip(words[k:k + len(want)], want)]
                    if min(each) < 0.8:
                        continue
                    # a longer heading beats a shorter one found inside it
                    score = sum(each) / len(each) + 0.01 * len(want) - 0.0005 * i
                    if score > best[1]:
                        best = (kind, score)
    return best


def a_date(s):
    s = s.replace("O", "0").replace("o", "0") if re.search(r"\d", s) and not re.search(r"[A-Za-z]{3}", s) else s
    m = re.search(r"(\d{1,2})\s*[-/. ]\s*(\d{1,2}|[A-Za-z]{3,9})\s*[-/. ,]\s*(\d{4}|\d{2})\b", s)
    if not m:
        return None
    d, mo, y = m.groups()
    mo = int(mo) if mo.isdigit() else MONTHS.get(mo[:3].lower(), 0)
    y = int(y) + (2000 if len(y) == 2 else 0)
    try:
        return date(y, mo, int(d))
    except ValueError:
        return None


NAME = re.compile(r"(?:patient'?s?\s*name|name\s*of\s*(?:the\s*)?patient|pt\.?\s*name|^\W*name)\s*[:;.\-]+\s*(.+)", re.I)
STOP = re.compile(r"\s+(?:age|sex|gender|uhid|ip\s*no|ipd|date|reg|ward|bed|d\.?o)\b.*", re.I)


def facts(lines):
    f = {"dates": []}
    for line in lines:
        if "name" not in f and (m := NAME.search(line)):
            name = re.sub(r"[^A-Za-z .]", " ", STOP.sub("", m.group(1)))
            name = re.sub(r"\b(mr|mrs|ms|smt|shri|sri|kumari|km)\b\.?", " ", name, flags=re.I)
            name = " ".join(name.replace(".", " ").split()).lower()
            if len(name) >= 3:
                f["name"] = name
        if "age" not in f and (m := re.search(r"\bage\b[^0-9]{0,14}(\d{1,3})\b", line, re.I)):
            f["age"] = int(m.group(1))
        if "sex" not in f and (m := re.search(r"\b(female|male)\b", line, re.I)):
            f["sex"] = m.group(1).lower()
        if "sex" not in f and (m := re.search(r"\b(?:sex|gender)\b\W{0,4}([MF])\b", line)):
            f["sex"] = {"M": "male", "F": "female"}[m.group(1)]
        if "diagnosis" not in f and (m := re.search(r"diagnosis\s*[:;.\-]+\s*(.{3,})", line, re.I)):
            f["diagnosis"] = plain(m.group(1))
        for key, pat in (("admitted", r"(?:date\s*of\s*admission|admitted\s*on|\bd\.?\s*o\.?\s*a\b\.?)(.*)"),
                         ("discharged", r"(?:date\s*of\s*discharge|discharged\s*on|\bd\.?\s*o\.?\s*d\b\.?)(.*)")):
            if key not in f and (m := re.search(pat, line, re.I)) and (d := a_date(m.group(1))):
                f[key] = d
        if d := a_date(line):
            f["dates"].append(d)
    whole = "\n".join(lines)
    low = whole.lower()
    f["reg_no"] = bool(re.search(r"\breg(?:n|istration|d)?\b\.?\s*(?:no|number|n0)?\W{0,4}[A-Z\-/ ]{0,8}\d{3,}", whole, re.I))
    f["sections"] = {k for k, names in SECTIONS.items() if any(n in low for n in names)}
    f["pre_vitals"] = bool(re.search(r"\bpre\b[^\n]{0,40}\d{2,3}\s*/\s*\d{2,3}|before[^\n]{0,40}\d{2,3}\s*/\s*\d{2,3}", low))
    f["post_vitals"] = bool(re.search(r"\bpost\b[^\n]{0,40}\d{2,3}\s*/\s*\d{2,3}|after[^\n]{0,40}\d{2,3}\s*/\s*\d{2,3}", low))
    f["continue_all"] = bool(re.search(r"\b(?:continue|cont|ct)\W*(?:all|same)\b|\brpt\s*all\b", low))
    f["doses"] = len(re.findall(r"dose\W{0,3}\d[^\n]{0,30}\d{1,2}\s*[-/. ]", low))
    return f


def quality(look):
    words = [w for line in look for w in line if re.search(r"\w{2,}", w["text"])]
    if not words:
        return 0, 0.0
    good = [w for w in words if w["conf"] >= 60]
    return len(good), len(good) / len(words)


def read_page(looks, number):
    """Join the readings into one page. Values that differ between readings become None."""
    lines = [text_lines(l) for l in looks]
    heads = [heading(l) for l in lines]
    kinds = {k for k, _ in heads if k}
    q = [quality(l) for l in looks]
    clear = max(x[1] for x in q) >= 0.72 and max(x[0] for x in q) >= 25
    page = {"number": number, "kind": kinds.pop() if len(kinds) == 1 else None, "clear": clear}
    fs = [facts(l) for l in lines]
    for key in ("name", "age", "sex", "diagnosis", "admitted", "discharged"):
        seen = [f[key] for f in fs if key in f]
        page[key] = seen[0] if len(seen) == len(fs) and all(s == seen[0] for s in seen) else None
        page[key + "_seen"] = bool(seen)
    page["diagnoses"] = [f["diagnosis"] for f in fs if "diagnosis" in f]
    page["dates"] = set().union(*(f["dates"] for f in fs))
    page["dates_both"] = set.intersection(*(set(f["dates"]) for f in fs))
    page["sections"] = set().union(*(f["sections"] for f in fs))
    for key in ("reg_no", "pre_vitals", "post_vitals"):
        page[key] = any(f[key] for f in fs)
    page["continue_all"] = any(f["continue_all"] for f in fs)
    page["doses"] = max(f["doses"] for f in fs)
    return page
