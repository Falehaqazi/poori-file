# How the code works

Follow the made-up fever file through the code, in this order. Its lab report says Sunita Yadav. Every other page says Sunita Verma.

## 1. The rules: `poori/rules.json`

Open it and search for `MG001A`. Under `claim` you see the four papers a fever claim needs: ward notes, treatment chart, a test report and the discharge summary. The two letters beside each one are the source, listed at the top of the file.

To add a treatment, add a block here. No code changes, unless it needs a kind of paper that is new.

## 2. The photo is read twice: `poori/photo.py`

- `even_light()`, line 23: takes the shadow out of the photo.
- `looks()`, line 31: reads the page twice, once with even light and once as it is.

## 3. Words become a page: `poori/pages.py`

- `heading()`, line 55: works out which paper it is from its title. Every word of the title has to match. This came from a real bug: "RECEIPT BY PATIENT" was once read as "treatment".
- `facts()`, line 95: pulls out the name, age, sex, illness, dates and registration number.
- `read_page()`, line 137: joins the two readings. If they disagree on a name, the name becomes `None`, which means "not sure".

## 4. The checking: `poori/check.py`

`check()`, line 25, goes through the file and makes a list of findings. Each one has a state:

- **fix**: something is wrong
- **look**: not sure, a person decides
- **ok**: fine

The two parts to know:

- `maybe_missing`, line 39: if a page could not be recognised, a paper is never called missing. It might be that page.
- `same_person()`, line 92: compares names, ages and sexes. Three pages say Verma and one says Yadav, so page 2 is named. If it were two against two, it would name both and not guess.

`every_day()`, line 120, looks for a ward note for each full day.

## 5. Findings become sentences: `poori/words.py`

`SAY`, line 16, holds every sentence, Hindi first, then English. To change the wording, change it here.

## 6. The page: `web/app.js`

- `start()`, line 37: loads Python and the text reader into the browser.
- `run()`, line 78: reads each photo and hands the words to the same Python files. There is no second copy of the rules.
- `results()`, line 102: draws the list.

## 7. The test: `evals/`

- `make()` in `make_files.py`, line 59: writes a complete file, then puts in 0 to 3 mistakes and keeps the answer key.
- `spoil()`, line 288: turns a clean page into a phone photo.
- `run.py`: checks the files and counts what was named, what went to a person and what was missed.

The saved results are in `results/`. The `.sha256` files are fingerprints of the code taken before each test, to show it was not changed while testing.

## If someone asks

**Why rules and not a language model?** The papers a claim needs are a published list. A rule can point to its source, gives the same answer each time and runs without sending the file anywhere.

**What is the hardest part left?** Handwriting. The checker sends handwritten pages to a person, so its value depends on how much of a real file is printed.

**How do you know it works?** On 100 fresh made-up files with 141 mistakes, it missed none and raised no false alarm. I made those files too, so real files are the next test.
