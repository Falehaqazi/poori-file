"""What the staff read, in Hindi and English. (Hindi needs a check by someone from an insurance desk.)"""
DOC = {
    "clinical_notes": ("क्लिनिकल नोट्स (भर्ती के नोट्स)", "Clinical notes"), "icp": ("रोज़ के वार्ड नोट्स (इनडोर केस पेपर)", "Daily ward notes (indoor case papers)"),
    "treatment": ("दवाओं का चार्ट", "Treatment chart"), "discharge": ("डिस्चार्ज समरी", "Discharge summary"),
    "dialysis_chart": ("डायलिसिस चार्ट", "Dialysis chart"), "any_report": ("जाँच की रिपोर्ट", "Test reports"), "cbc": ("CBC रिपोर्ट", "CBC report"),
    "esr": ("ESR रिपोर्ट", "ESR report"), "smear": ("पेरिफेरल स्मीयर रिपोर्ट", "Peripheral smear report"), "lft": ("LFT रिपोर्ट", "LFT report"),
    "kft": ("KFT रिपोर्ट", "KFT report"), "ns1": ("डेंगू NS1 रिपोर्ट", "Dengue NS1 report"), "ot_notes": ("ऑपरेशन नोट्स", "Operation notes"),
    "surgery_photo": ("ऑपरेशन के समय की फोटो", "Photo during surgery"), "bite_photo": ("काटने के घाव की फोटो", "Photo of the bite"),
    "proctoscopy": ("प्रोक्टोस्कोपी रिपोर्ट", "Proctoscopy report"), "vaccine_bill": ("वैक्सीन का बिल या बारकोड", "Vaccine bill or barcode"),
    "acknowledgement": ("मरीज़ के हस्ताक्षर या अंगूठे वाला पेपर", "Paper with the patient's signature or thumbprint"), "other": ("दूसरा पेपर", "Other paper"),
}
PART = {"complaints": ("भर्ती के समय की तकलीफ़", "complaints at admission"), "investigations": ("जाँचें", "investigations"),
        "treatment_given": ("दिया गया इलाज", "treatment given"), "advice": ("छुट्टी के समय की सलाह", "advice at discharge")}
WHAT = {"name": ("नाम", "name"), "age": ("उम्र", "age"), "sex": ("लिंग", "sex")}
SEX = {"male": ("पुरुष", "male"), "female": ("महिला", "female")}
SAY = {
    "have": ("{doc} है।", "{doc}: found."), "missing": ("{doc} फ़ाइल में नहीं है। इसे लगाइए।", "{doc} is not in the file. Please add it."),
    "maybe_missing": ("{doc} नहीं मिला, पर {pages} पढ़ा नहीं गया। देखिए, कहीं वही तो नहीं।", "{doc} was not found, but {pages} could not be read. Please check whether that is it."),
    "photo": ("{doc} का पेपर है। देख लीजिए कि फोटो साफ़ है, मरीज़ की है और उस पर तारीख़ है।", "{doc}: the paper is there. Check that the photo is clear, shows this patient and has a date."),
    "unknown_page": ("यह पेपर कौन सा है, समझ नहीं आया। खुद देखिए।", "Could not tell what this paper is. Please look at it."),
    "unclear_page": ("{doc} है, पर लिखावट साफ़ नहीं पढ़ी गई। खुद देखिए।", "{doc}: the paper is there, but the writing could not be read. Please look at it."),
    "differs": ("{pages} पर {what} \"{here}\" है, बाकी पेपर पर \"{usual}\"। मिलाकर देखिए।", "On {pages} the {what} is \"{here}\". The other papers say \"{usual}\". Please check."),
    "split": ("कागज़ों पर {what} अलग-अलग है: {values}। सही कौन सा है, देखिए।", "The {what} differs between papers: {values}. Please check which is right."),
    "unread": ("{pages} पर {what} पढ़ने में साफ़ नहीं है। खुद मिलाइए।", "The {what} on {pages} could not be read for sure. Please compare it yourself."),
    "same": ("सब पेपर पर {what} एक ही है: {usual}।", "The {what} is the same on every paper: {usual}."),
    "diagnosis": ("{pages} पर बीमारी \"{said}\" लिखी है, जो इस पैकेज से मेल नहीं खाती। डॉक्टर से पूछिए।", "On {pages} the illness is \"{said}\", which does not fit this package. Ask the doctor."),
    "diagnosis_ok": ("बीमारी पैकेज से मेल खाती है।", "The illness fits the package."),
    "diagnosis_unread": ("बीमारी का नाम साफ़ नहीं पढ़ा गया। देखिए कि पैकेज से मेल खाती है।", "The illness could not be read for sure. Check that it fits the package."),
    "no_reg": ("{doc} पर डॉक्टर का रजिस्ट्रेशन नंबर नहीं दिखा।", "No doctor's registration number was found on the {doc}."),
    "discharge_gap": ("डिस्चार्ज समरी में \"{part}\" नहीं मिला। डॉक्टर से पूरा कराइए।", "The discharge summary does not show \"{part}\". Ask the doctor to complete it."),
    "pre_vitals": ("डायलिसिस से पहले का BP नहीं मिला।", "BP before dialysis was not found."), "post_vitals": ("डायलिसिस के बाद का BP नहीं मिला।", "BP after dialysis was not found."),
    "continue_all": ("{pages} पर सिर्फ़ \"continue all\" जैसा नोट है। ऐसा नोट नहीं माना जाता।", "{pages} has a note that only says something like \"continue all\". That is not accepted."),
    "doses": ("वैक्सीन की खुराक की तारीख़ें नहीं मिलीं।", "The dates of the vaccine doses were not found."),
    "stay_dates": ("भर्ती और छुट्टी की तारीख़ मेल नहीं खाती या पढ़ी नहीं गई। देखिए।", "The admission and discharge dates do not agree or could not be read. Please check."),
    "day_missing": ("{day} का वार्ड नोट नहीं मिला। देखिए कि उस दिन का नोट फ़ाइल में लगना रह तो नहीं गया।", "No ward note was found for {day}. Check whether that day's note was left out of the file."),
    "days_unread": ("वार्ड नोट्स की सारी तारीख़ें नहीं पढ़ी गईं। हर दिन का नोट गिन लीजिए।", "Not every date in the ward notes could be read. Please count one note for each day."),
    "days_ok": ("हर दिन का वार्ड नोट है।", "There is a ward note for every day."), "send_by": ("क्लेम भेजने की आख़िरी तारीख़: {day}। (निजी अस्पताल, छुट्टी के 7 दिन के भीतर)", "The last day to send this claim is {day}. (Private hospitals, 7 days after discharge)"),
}


def show_day(iso):
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


def sentence(f, lang="hi"):
    i = 0 if lang == "hi" else 1
    code, info = f["code"], {}
    head, _, tail = code.partition("_")
    if head in WHAT and tail in ("differs", "split", "unread", "same"):
        code, info["what"] = tail, WHAT[head][i]
    show = lambda v: SEX[v][i] if v in SEX else str(v).title()
    if "pages" in f and f["pages"]:
        info["pages"] = ("पेज " if i == 0 else "page " if len(f["pages"]) == 1 else "pages ") + ", ".join(map(str, sorted(set(f["pages"]))))
    if "doc" in f:
        info["doc"] = DOC[f["doc"]][i]
    if "part" in f:
        info["part"] = PART[f["part"]][i]
    if "day" in f:
        info["day"] = show_day(f["day"])
    for k in ("here", "usual"):
        if k in f:
            info[k] = show(f[k])
    if "values" in f:
        info["values"] = ", ".join(show(v) for v in f["values"])
    if "said" in f:
        info["said"] = f["said"]
    s = SAY[code][i].format(**info)
    return s[:1].upper() + s[1:]
