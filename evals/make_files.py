"""Made-up claim files, drawn as phone photos of printed pages. No real patient is in here.

Each file starts complete. Then 0 to 3 mistakes are put in, and the list of mistakes is the answer key.
"""
import random
from datetime import date, timedelta

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/truetype/"
STYLES = [("liberation/LiberationSans-Regular.ttf", "liberation/LiberationSans-Bold.ttf"),
          ("liberation/LiberationSerif-Regular.ttf", "liberation/LiberationSerif-Bold.ttf"),
          ("dejavu/DejaVuSans.ttf", "dejavu/DejaVuSans-Bold.ttf"),
          ("crosextra/Carlito-Regular.ttf", "crosextra/Carlito-Bold.ttf")]
WOMEN = "Sunita Rekha Shabana Meena Pooja Kiran Farida Geeta Anjali Rukhsar Savitri Neelam".split()
MEN = "Ramesh Imran Suresh Deepak Arif Mohan Vikas Salman Rajesh Anil Naseem Harish".split()
LAST = "Verma Khan Yadav Mishra Ansari Gupta Singh Maurya Siddiqui Tiwari Pal Rawat".split()
DOCTORS = ["Dr. A. Sample", "Dr. B. Sample", "Dr. C. Sample", "Dr. D. Sample"]
HOSPITALS = ["Sample Hospital A", "Sample Hospital B", "Sample Hospital C", "Sample Hospital D"]

HEAD = {
    "clinical_notes": ["CLINICAL NOTES", "ADMISSION NOTES", "INITIAL ASSESSMENT", "HISTORY AND EXAMINATION"],
    "icp": ["INDOOR CASE PAPERS", "DAILY PROGRESS NOTES", "PROGRESS NOTES", "IPD CASE SHEET"],
    "treatment": ["TREATMENT CHART", "TREATMENT SHEET", "DRUG CHART", "MEDICATION CHART"],
    "discharge": ["DISCHARGE SUMMARY", "DISCHARGE CARD", "DISCHARGE CERTIFICATE"],
    "dialysis_chart": ["DIALYSIS CHART", "HAEMODIALYSIS RECORD", "HEMODIALYSIS CHART"],
    "cbc": ["COMPLETE BLOOD COUNT", "HAEMOGRAM", "CBC REPORT"], "esr": ["ERYTHROCYTE SEDIMENTATION RATE", "ESR REPORT"],
    "smear": ["PERIPHERAL BLOOD FILM", "PERIPHERAL SMEAR"], "lft": ["LIVER FUNCTION TEST", "LFT REPORT"],
    "kft": ["KIDNEY FUNCTION TEST", "RENAL FUNCTION TEST"], "ns1": ["DENGUE NS1 ANTIGEN", "DENGUE SEROLOGY"],
    "ot_notes": ["OPERATION NOTES", "OPERATIVE NOTES", "OT NOTES"],
    "surgery_photo": ["INTRA OPERATIVE PHOTOGRAPH", "PHOTOGRAPH DURING SURGERY"],
    "bite_photo": ["CLINICAL PHOTOGRAPH OF BITE", "WOUND PHOTOGRAPH"], "proctoscopy": ["PROCTOSCOPY REPORT", "PROCTOSCOPY FINDINGS"],
    "vaccine_bill": ["VACCINE INVOICE", "ANTI RABIES VACCINE INVOICE"], "acknowledgement": ["PATIENT ACKNOWLEDGEMENT", "BENEFICIARY DECLARATION"],
    "other": ["HOSPITAL BILL", "GENERAL CONSENT", "DIET CHART"],
}
# Headings the checker has never been given. The right answer for these is "please look".
ODD = {"icp": ["WARD ROUND BOOK"], "treatment": ["NURSING RECORD OF DRUGS"], "discharge": ["RELIEVING SLIP"],
       "dialysis_chart": ["MACHINE SESSION SHEET"], "ot_notes": ["THEATRE REGISTER COPY"], "clinical_notes": ["CASUALTY SHEET"],
       "acknowledgement": ["RECEIPT BY PATIENT"]}
ILL = {"MG072A": "Chronic Kidney Disease stage 5", "MG001A": "Acute febrile illness", "MG004A": "Dengue fever",
       "ER003A": "Dog bite, right leg, category III", "SG032A": "Haemorrhoids grade III"}
OTHER_ILL = ["Acute gastroenteritis", "Pneumonia", "Appendicitis", "Migraine"]
CLAIM = {"MG072A": ["icp", "dialysis_chart", "kft", "discharge"], "MG001A": ["icp", "treatment", "cbc", "lft", "discharge"],
         "MG004A": ["icp", "treatment", "cbc", "ns1", "discharge"], "ER003A": ["clinical_notes", "icp", "vaccine_bill", "acknowledgement"],
         "SG032A": ["icp", "ot_notes", "surgery_photo", "discharge"]}
PRE = {"MG072A": ["clinical_notes", "kft"], "MG001A": ["clinical_notes", "cbc", "esr", "smear", "lft"],
       "MG004A": ["clinical_notes", "cbc", "ns1", "smear"], "ER003A": ["clinical_notes", "bite_photo"], "SG032A": ["clinical_notes", "proctoscopy"]}
# Papers whose loss is a real gap (any single report will do for dialysis and fever claims)
LOSABLE = {("MG001A", "claim"): ["icp", "treatment", "discharge"], ("MG072A", "claim"): ["icp", "dialysis_chart", "kft", "discharge"],
           ("MG004A", "claim"): ["icp", "treatment", "cbc", "discharge"]}
LABS = ("cbc", "esr", "smear", "lft", "kft", "ns1", "proctoscopy")


def day(d, style):
    return d.strftime(["%d/%m/%Y", "%d-%b-%Y", "%d.%m.%y", "%d %b %Y"][style])


def make(seed):
    r = random.Random(seed)
    pack = r.choice(list(ILL))
    stage = "claim" if r.random() < 0.7 else "preauth"
    sex = r.choice(["Female", "Male"])
    who = {"name": f"{r.choice(WOMEN if sex == 'Female' else MEN)} {r.choice(LAST)}", "sex": sex, "age": r.randint(19, 76)}
    a = date(2026, r.randint(1, 11), r.randint(1, 24))
    stay = {"MG072A": 1, "ER003A": 1}.get(pack, r.randint(3, 6))
    d = a + timedelta(stay)
    kinds = list((CLAIM if stage == "claim" else PRE)[pack])
    look = {"font": r.choice(STYLES), "date": r.randrange(4), "hospital": r.choice(HOSPITALS), "doctor": r.choice(DOCTORS),
            "name_label": r.choice(["Patient Name", "Name of Patient", "Name", "Pt. Name"]), "box": r.random() < 0.5}
    pages = [{"kind": k, "who": dict(who), "ill": ILL[pack], "a": a, "d": d, "skip": set(), "head": r.choice(HEAD[k])} for k in kinds]
    mistakes = []

    def pick(cond):
        c = [p for p in pages if cond(p)]
        return r.choice(c) if c else None
    options = ["lose", "name", "age", "ill", "reg", "section", "day", "vitals", "doses", "continue"]
    for kind in r.sample(options, len(options)):
        if len(mistakes) >= seed % 4:
            break
        touched = {m.get("page_id") for m in mistakes}
        free = lambda p: id(p) not in touched
        if kind == "lose":
            p = pick(lambda p: free(p) and p["kind"] in LOSABLE.get((pack, stage), kinds) and
                     not (p["kind"] == "kft" and stage == "preauth" and len(kinds) < 2))
            if p and len(pages) > 2:
                pages.remove(p)
                mistakes.append({"kind": "missing", "doc": "any_report" if p["kind"] == "kft" else p["kind"]})
        elif kind == "name":
            p = pick(lambda p: free(p) and p["kind"] in LABS + ("treatment", "ot_notes", "vaccine_bill"))
            if p and len(pages) > 2:
                first, last = who["name"].split()
                other = r.choice([f"{first} {r.choice([x for x in LAST if x != last])}",
                                  f"{r.choice([x for x in (WOMEN if sex == 'Female' else MEN) if x != first])} {last}",
                                  first[:-1] + {"a": "i", "i": "a"}.get(first[-1], first[-1] + "a") + " " + last])
                p["who"]["name"] = other
                mistakes.append({"kind": "name", "page_id": id(p)})
        elif kind == "age":
            p = pick(lambda p: free(p) and p["kind"] in LABS + ("treatment", "ot_notes"))
            if p and len(pages) > 2:
                p["who"]["age"] = max(18, who["age"] + r.choice([-10, -3, 4, 10, 12]))
                if p["who"]["age"] != who["age"]:
                    mistakes.append({"kind": "age", "page_id": id(p)})
        elif kind == "ill":
            p = pick(lambda p: free(p) and p["kind"] in ("discharge", "clinical_notes"))
            if p:
                p["ill"] = r.choice(OTHER_ILL)
                mistakes.append({"kind": "diagnosis", "page_id": id(p)})
        elif kind == "reg":
            p = pick(lambda p: free(p) and p["kind"] in LABS)
            if p:
                p["skip"].add("reg")
                mistakes.append({"kind": "no_reg", "page_id": id(p)})
        elif kind == "section":
            p = pick(lambda p: free(p) and p["kind"] == "discharge")
            if p:
                s = r.choice(["complaints", "investigations", "treatment_given", "advice"])
                p["skip"].add(s)
                mistakes.append({"kind": "discharge_gap", "part": s, "page_id": id(p)})
        elif kind == "day" and stage == "claim" and stay >= 3 and any(p["kind"] == "discharge" for p in pages):
            p = pick(lambda p: free(p) and p["kind"] == "icp")
            if p:
                g = a + timedelta(r.randint(1, stay - 1))
                p["skip"].add(g)
                mistakes.append({"kind": "day_missing", "day": str(g), "page_id": id(p)})
        elif kind == "vitals":
            p = pick(lambda p: free(p) and p["kind"] == "dialysis_chart")
            if p:
                v = r.choice(["pre_vitals", "post_vitals"])
                p["skip"].add(v)
                mistakes.append({"kind": v, "page_id": id(p)})
        elif kind == "doses" and pack == "ER003A" and stage == "claim":
            p = pick(lambda p: free(p) and p["kind"] == "clinical_notes")
            if p:
                p["skip"].add("doses")
                mistakes.append({"kind": "doses", "page_id": id(p)})
        elif kind == "continue":
            p = pick(lambda p: free(p) and p["kind"] == "icp")
            if p and stay >= 3:
                p["skip"].add("continue")
                mistakes.append({"kind": "continue_all", "page_id": id(p)})
    odd = []
    for p in pages:
        if p["kind"] in ODD and r.random() < 0.06:
            p["head"] = r.choice(ODD[p["kind"]])
            odd.append(p["kind"])
    if r.random() < 0.5:
        pages.append({"kind": "other", "who": dict(who), "ill": ILL[pack], "a": a, "d": d, "skip": set(), "head": r.choice(HEAD["other"])})
    r.shuffle(pages)
    where = {id(p): i + 1 for i, p in enumerate(pages)}
    for m in mistakes:
        if "page_id" in m:
            m["page"] = where[m.pop("page_id")]
    # Many small hospitals fill printed forms by hand. Those pages have a readable heading and nothing else.
    told = {m.get("page") for m in mistakes}
    for i, p in enumerate(pages):
        if p["kind"] in ("icp", "treatment", "clinical_notes", "ot_notes") and i + 1 not in told and r.random() < 0.15:
            p["hand"] = True
    images = []
    for i, p in enumerate(pages):
        bad = r.random() < 0.05
        images.append(spoil(draw(p, pack, stage, look, r), r, bad))
        p["bad"] = bad or bool(p.get("hand"))
    return {"seed": seed, "package": pack, "stage": stage, "mistakes": mistakes, "odd_headings": odd,
            "pages": [{"kind": p["kind"], "bad": p["bad"]} for p in pages]}, images


def body(p, pack, stage, look, r):
    k, s, dt = p["kind"], p["skip"], lambda x: day(x, look["date"])
    a, d = p["a"], p["d"]
    bp = lambda: f"{r.randint(110, 160)}/{r.randint(70, 98)}"
    stay = [f"Date of Admission: {dt(a)}"]
    if k in ("discharge", "icp"):
        stay.append(f"Date of Discharge: {dt(d)}" if k == "discharge" else f"Ward: General   Bed No: {r.randint(1, 30)}")
    if k == "clinical_notes":
        out = stay + [f"Provisional Diagnosis: {p['ill']}", "Chief complaints: as told by patient for 3 days",
                      f"On examination: Pulse {r.randint(72, 110)}/min  BP {bp()}  Temp {r.randint(98, 103)} F", "General condition fair, conscious and oriented",
                      "Plan: admit, investigate and treat as advised"]
        if pack == "ER003A":
            out += ["Wound washed with soap and water for 15 minutes"]
            if stage == "claim":
                out += ["Anti rabies vaccine plan as below"] + ([] if "doses" in s else [f"Dose {i + 1} given on {dt(a + timedelta(x))}" for i, x in enumerate((0, 3, 7))])
        if pack == "SG032A":
            out += ["Bleeding per rectum on and off for 6 months"]
        return out
    if k == "icp":
        out, x = stay + [f"Diagnosis: {p['ill']}"], a
        while x <= d:
            if x not in s:
                extra = "Continue all" if "continue" in s and x == a + timedelta(1) else r.choice(["Patient comfortable, taking orally", "Vitals stable, no fresh complaint", "Fluids given, urine output adequate"])
                out += [f"{dt(x)}   Pulse {r.randint(70, 104)}  BP {bp()}  Temp {r.randint(98, 102)} F", f"    {extra}"]
            x += timedelta(1)
        return out
    if k == "treatment":
        return [f"Date of Admission: {dt(a)}", "Drug                    Dose        Route     Times",
                "Inj. Pantoprazole       40 mg       IV        once daily", "Tab. Paracetamol        650 mg      Oral      three times",
                "IV Ringer Lactate       500 ml      IV        twice daily", "Tab. Multivitamin       1 tab       Oral      once daily", f"Chart closed on {dt(d)}"]
    if k == "discharge":
        out = stay + [f"Final Diagnosis: {p['ill']}"]
        if "complaints" not in s:
            out += ["Presenting complaints: symptoms for 3 days before admission"]
        if "investigations" not in s:
            out += ["Investigations: enclosed, values noted in file"]
        if "treatment_given" not in s:
            out += ["Treatment given: medicines and care as per chart"]
        out += ["Condition: stable, walking, vitals normal"]
        if "advice" not in s:
            out += ["Advice: rest, plenty of fluids, come back after 7 days"]
        return out
    if k == "dialysis_chart":
        out = [f"Date: {dt(a)}", "Dialyser: F6   Duration: 4 hours   Access: AV fistula", "Heparin 5000 units, blood flow 250 ml per minute"]
        if "pre_vitals" not in s:
            out += [f"Pre dialysis    BP {bp()}   Pulse {r.randint(70, 100)}   Weight 58.5 kg"]
        out += ["During dialysis no cramps and no bleeding seen"]
        if "post_vitals" not in s:
            out += [f"Post dialysis   BP {bp()}   Pulse {r.randint(70, 100)}   Weight 56.0 kg"]
        return out + ["Technician on duty: R. Kumar"]
    if k in LABS:
        rows = {"cbc": ["Haemoglobin        11.2 g/dl     12 to 16", "Total WBC count    4300 /cumm    4000 to 11000", "Platelet count     92000 /cumm   150000 to 410000"],
                "esr": ["ESR (Westergren)   34 mm/hr      0 to 20"], "smear": ["RBC normocytic normochromic", "Platelets reduced on film", "No malarial parasite seen"],
                "lft": ["Bilirubin total    0.9 mg/dl     0.2 to 1.2", "SGOT               62 U/L        5 to 40", "SGPT               58 U/L        5 to 45"],
                "kft": ["Serum creatinine   7.8 mg/dl     0.6 to 1.2", "Blood urea         142 mg/dl     15 to 45", "Potassium          5.4 mEq/L     3.5 to 5.1"],
                "ns1": ["NS1 antigen by ELISA   Positive", "Dengue IgM             Negative"],
                "proctoscopy": ["Internal piles seen at 3, 7 and 11 o clock", "No growth or ulcer seen"]}[k]
        return [f"Sample date: {dt(a)}   Report date: {dt(a)}", f"Referred by: {look['doctor']}", "Test               Result        Normal range"] + rows + ["Results to be read with the clinical picture", "End of report"]
    if k == "ot_notes":
        return [f"Date of surgery: {dt(a + timedelta(1))}", f"Diagnosis: {p['ill']}", "Operation: open haemorrhoidectomy", f"Surgeon: {look['doctor']}   Anaesthesia: spinal",
                "Start 10:15 am   End 11:00 am", "Steps: position given, piles held and tied at the base,", "tissue removed, bleeding controlled, pack placed", "Patient shifted to ward in stable condition"]
    if k in ("surgery_photo", "bite_photo"):
        return [f"Date: {dt(a)}  Time: 11:20 am", "Photograph fixed below, taken by hospital staff", "with the permission of the patient", "PHOTO"]
    if k == "vaccine_bill":
        return [f"Invoice date: {dt(a)}   Invoice No: {r.randint(1000, 9999)}", "Item                         Batch       Qty", "Rabies vaccine (human)       RB2291      3", "Barcode sticker fixed below", "Sold by hospital pharmacy"]
    if k == "acknowledgement":
        return [f"Date: {dt(d)}", "I have received free treatment at this hospital", "under the Ayushman scheme and paid no money.", "Signature or thumb impression of patient"]
    return [f"Date: {dt(d)}", "This page is kept for hospital records only", "Room charges, nursing and other items as per package", "No extra money was taken from the patient"]


def draw(p, pack, stage, look, r):
    W, H = 1100, 1500
    im = Image.new("RGB", (W, H), (252, 251, 247))
    g = ImageDraw.Draw(im)
    f = lambda size, bold=0: ImageFont.truetype(FONT + look["font"][bold], size)
    g.text((W / 2, 70), look["hospital"], font=f(38, 1), fill=(25, 25, 60), anchor="mm")
    g.text((W / 2, 112), "Sample only. Not a real hospital.", font=f(22), fill=(60, 60, 60), anchor="mm")
    g.line((60, 140, W - 60, 140), fill=(40, 40, 40), width=2)
    g.text((W / 2, 180), p["head"], font=f(32, 1), fill=(20, 20, 20), anchor="mm")
    y = 230
    w = p["who"]
    if p.get("hand"):
        g.text((80, y), "Name: ", font=f(25), fill=(20, 20, 20))
        for n in range(r.randint(9, 16)):
            x, yy = 180 if n == 0 else 90, 246 + n * 58
            for _ in range(r.randint(3, 9)):
                m = r.randint(5, 14)
                g.line([(x + i * 9, yy + r.randint(-13, 13)) for i in range(m)], fill=(25, 35, 130), width=3, joint="curve")
                x += m * 9 + r.randint(14, 30)
                if x > 900:
                    break
        return im
    g.text((80, y), f"{look['name_label']}: {w['name']}", font=f(25), fill=(20, 20, 20))
    g.text((640, y), f"Age: {w['age']} years    Sex: {w['sex']}", font=f(25), fill=(20, 20, 20))
    if look["box"]:
        g.rectangle((64, y - 12, W - 64, y + 42), outline=(90, 90, 90), width=2)
    y += 72
    for line in body(p, pack, stage, look, r):
        if line == "PHOTO":
            g.rectangle((250, y + 10, 850, y + 460), fill=(176, 140, 122), outline=(80, 60, 50), width=3)
            for _ in range(14):
                x0, y0 = r.randint(260, 760), r.randint(y + 20, y + 380)
                c = r.randint(-30, 30)
                g.ellipse((x0, y0, x0 + r.randint(20, 90), y0 + r.randint(20, 70)), fill=(170 + c, 110 + c, 100 + c))
            y += 480
            continue
        g.text((80, y), line, font=f(25), fill=(20, 20, 20))
        y += 44
    y = max(y + 60, 1230)
    pts = [(720 + i * 12, y + r.randint(-22, 14)) for i in range(16)]
    g.line(pts, fill=(30, 40, 140), width=4, joint="curve")
    label = {"clinical_notes": "Treating doctor"}.get(p["kind"], "Signature")
    if p["kind"] in LABS:
        label = "Pathologist"
    g.text((700, y + 34), f"{label}: {look['doctor']}" if p["kind"] not in ("acknowledgement", "other") else "Signature", font=f(22), fill=(20, 20, 20))
    if p["kind"] not in ("acknowledgement", "other", "vaccine_bill") and "reg" not in p["skip"]:
        g.text((700, y + 66), r.choice(["Reg. No. 00000", "Registration No: 00000", "Regn No. 00000"]), font=f(22), fill=(20, 20, 20))
    return im


def spoil(im, r, bad):
    """A phone photo: tilt, shadow, blur, noise, JPEG. A bad page is one nobody could read well."""
    im = im.rotate(r.uniform(-1.3, 1.3), expand=True, fillcolor=(120, 112, 104), resample=Image.BICUBIC)
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    gx, gy = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    t = r.uniform(0, 6.28)
    a *= (1 - r.uniform(0, 0.3) * (0.5 + 0.5 * (gx * np.cos(t) + gy * np.sin(t))))[..., None]
    a += np.random.default_rng(r.randrange(2 ** 31)).normal(0, r.uniform(2, 9), a.shape)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r.uniform(3.6, 5.5) if bad else r.uniform(0.3, 1.5)))
    return im
