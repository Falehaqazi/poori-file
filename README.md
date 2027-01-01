# पूरी फ़ाइल (Poori File): check a claim file before you send it

A small hospital's insurance desk photographs the papers in an Ayushman Bharat (PM-JAY) claim file. The page says, in Hindi or English, which paper is missing, which details do not match, and what a person still has to look at.

**This is an early demo. Every patient, hospital and paper in here is made up. It has not been tested in a hospital, so please don't put real patients' papers in it.**

## Try it

The demo is at https://falehaqazi.github.io/poori-file/. Open it and press one of the two made-up files.

To run it yourself:

```
python3 -m http.server 8000
```

Then open http://localhost:8000. It needs the internet the first time, to load the text reader. The photos are read in the browser and are not uploaded.

Or from the command line, with Tesseract installed (`apt install tesseract-ocr`):

```
pip install -r requirements.txt
python3 -m poori MG001A claim web/samples/gaps1.jpg web/samples/gaps2.jpg web/samples/gaps3.jpg web/samples/gaps4.jpg --english
```

## What it checks

- Every paper the package needs, at admission (pre-auth) and at claim.
- Name, age and sex are the same on every paper.
- The illness written in the file fits the package.
- Reports carry a doctor's registration number.
- There is a ward note for each full day of the stay.
- The discharge summary has complaints, investigations, treatment and advice.
- Dialysis charts have readings before and after. Bite files have vaccine dose dates.
- The last day to send the claim.

It covers five treatments: dialysis (MG072A), acute fever (MG001A), dengue (MG004A), animal bite (ER003A) and piles surgery (SG032A).

## Two promises

1. **It does not call a paper missing while any page is unread.** It asks a person to look instead.
2. **It never says a claim will be accepted, and never writes or changes a medical record.** It only points at gaps.

Each page is read twice, in two ways. A name, age, sex or date counts only when both readings agree.

## Results

Made-up files, drawn as phone photos with tilt, shadow, blur and noise. Mistakes were put in and written down first, so the misses can be counted. The code was locked before each test.

| | First test | Second test |
|---|---|---|
| Files | 100 | 100 |
| Mistakes put in | 138 | 141 |
| Named exactly | 118 | 115 |
| Sent to a person to look | 19 | 26 |
| **Missed without a word** | **1** | **0** |
| **False alarms** | **1** | **0** |
| "Please look" notes per file | 2.4 | 2.7 |

The miss and the false alarm came from one file, where only two pages could be read for the name and they disagreed. The checker blamed the wrong one. It now shows both names and does not guess. The second test is a new set drawn after that fix.

After both tests, the hospital and doctor names in the made-up files were changed to plain ones like "Sample Hospital A". Drawn again with the new names, the second test gives 114 named exactly and 27 sent to a person, still with 0 missed and 0 false alarms, and the simple checklist calls 32 papers missing that were there. The table and `results/` keep the original runs, so the saved hash of `evals/make_files.py` is the older version's.

A simple checklist that searches for each paper's name also found every missing paper. But in the second test it called 33 papers missing that were there. Poori File did that 0 times.

**Read these with care.** The same person wrote the made-up files and the checker, so this shows it does what was intended. It does not show how it does on real files. With 0 missed out of 141, the true rate could still be as high as 2.6% (95% interval) even on files like these.

## What it cannot do

- **Handwriting.** Pages filled in by hand go to "please look". Many real files may be mostly handwritten.
- **Signatures, stamps and photos.** It sees that the page is there. It cannot judge them.
- **Text inside a drawn box** is often read by only one of the two readings, so it asks a person.
- **Every state.** The paper lists come from Himachal Pradesh and Kerala, because Uttar Pradesh's own list could not be opened. Check them against your state's list.
- **Cataract and caesarean.** Both are common, but no official paper list could be found for them, so they are left out.
- The Hindi has not been checked by someone who works at an insurance desk.

## Where the rules come from

- Himachal Pradesh: Health Benefit Package 2022, mandatory documents columns
- Kerala State Health Agency: circular on day-care claims (22 July 2020), treatment guidelines (September and 6 October 2020), adjudicators' orientation (July 2020)
- National Health Authority: Claims Adjudication Manual 2.0

Each rule in `poori/rules.json` names its source, and the page shows it beside each finding.

## Run the tests

```
python3 -m pytest tests
python3 -m evals.run my_test 7000 100
```

`docs/WALKTHROUGH.md` follows one file through the code.
