from datetime import date

from poori.check import PACKAGES, RULES, check
from poori.pages import a_date, heading
from poori.words import DOC, SAY, sentence

HEAD = {"icp": "Progress Notes", "treatment": "Treatment Chart", "cbc": "CBC Report", "discharge": "Discharge Summary"}


def page(kind, name="Sunita Verma", age=40, extra=(), conf=95):
    body = {"icp": ["Date of Admission: 01/03/2026", "Diagnosis: Acute febrile illness", "01/03/2026 BP 120/80 stable", "02/03/2026 BP 120/80 stable", "03/03/2026 BP 118/76 stable"],
            "treatment": ["Tab Paracetamol 650 mg three times daily", "IV fluids 500 ml twice daily for two days in ward"],
            "cbc": ["Haemoglobin 11.2 normal range 12 to 16", "Total count 4300 per cumm", "Pathologist Dr Sample Reg. No. 00000"],
            "discharge": ["Date of Admission: 01/03/2026", "Date of Discharge: 03/03/2026", "Final Diagnosis: Acute febrile illness", "Presenting complaints: fever",
                          "Investigations: enclosed", "Treatment given: as per chart", "Advice: rest"]}[kind]
    lines = ["Sample Hospital A", HEAD[kind], f"Patient Name: {name}", f"Age: {age} years Sex: Female"] + body + list(extra) + ["kept in the hospital file for the record of this patient only"]
    look = [[{"text": w, "conf": conf} for w in l.split()] for l in lines]
    return [look, look]


def full():
    return [page("icp"), page("treatment"), page("cbc"), page("discharge")]


def codes(pages, state):
    return {f["code"] for f in check(pages, "MG001A")["findings"] if f["state"] == state}


def test_complete_file_has_nothing_to_fix():
    assert codes(full(), "fix") == set() and codes(full(), "look") == set()


def test_missing_paper():
    f = [x for x in check(full()[:3], "MG001A")["findings"] if x["code"] == "missing"]
    assert [x["doc"] for x in f] == ["discharge"]


def test_never_missing_while_a_page_is_unread():
    unread = [[[{"text": "~~", "conf": 5}]]] * 2
    pages = full()[:3] + [unread]
    assert "missing" not in codes(pages, "fix") and "maybe_missing" in codes(pages, "look")


def test_other_name_and_age():
    p = full()
    p[2] = page("cbc", name="Sunita Yadav", age=52)
    assert {"name_differs", "age_differs"} <= codes(p, "fix")


def test_even_split_does_not_guess():
    p = [page("icp"), page("discharge", name="Sunita Yadav")]
    assert "name_split" in codes(p, "fix") and "name_differs" not in codes(p, "fix")


def test_readings_that_disagree_go_to_a_person():
    p = full()
    p[2] = [page("cbc")[0], page("cbc", name="Sunita Vema")[0]]
    assert "name_differs" not in codes(p, "fix") and "name_unread" in codes(p, "look")


def test_day_without_note():
    p = full()
    p[0] = [[l for l in look if l[0]["text"] != "02/03/2026"] for look in p[0]]
    assert "day_missing" in codes(p, "fix")


def test_headings():
    assert heading(["RECEIPT BY PATIENT"])[0] is None
    assert heading(["Sample Hospital A", "DISCHARGE SUMMARY"])[0] == "discharge"


def test_dates():
    assert a_date("12-Nov-2026") == a_date("12.11.26") == a_date("12/11/2026") == date(2026, 11, 12)
    assert a_date("BP 120/80") is None


def test_every_rule_has_words_and_a_source():
    for p in PACKAGES.values():
        for stage in ("preauth", "claim"):
            for doc, source in p[stage]:
                assert doc in DOC and source in RULES["sources"]
    assert all(len(v) == 2 for v in SAY.values())


def test_sentences_in_both_languages():
    p = full()[:3] + [page("cbc", name="Asha Pal", age=20)]
    for f in check(p, "MG001A")["findings"]:
        assert sentence(f, "hi") and sentence(f, "en")
        assert "approved" not in sentence(f, "en")
