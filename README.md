# JLPT N5 · দুই দিনের শেষ রিভিশন (Bangla)

A 98-page Bangla revision book for the JLPT N5 exam, written for someone who
has already studied Minna no Nihongo I–II and has two days left before the
test. Every kanji carries furigana, every rule has an example and a trap note,
and the whole syllabus sits in one printable A4 PDF.

**Download:** [exports/jlpt-n5-bangla.pdf](exports/jlpt-n5-bangla.pdf)

Author: Md Mominur Islam

## What is inside

| Part | Pages | Content |
| --- | --- | --- |
| Start here | 1–10 | Cover, how to use the book, contents, two-day plan, six-hour plan, exam structure and timing |
| Kana and numbers | 11–21 | Kana drills, pronunciation exceptions, counters, dates and time (+ drills) |
| Verbs | 22–43 | Verb groups, ます/て/ない/た/plain forms, たい, つもり, たら, ても, exceptions, 25-verb table, drills |
| Particles | 44–53 | は vs が, に/で/を/と/も, exceptional particle uses, word order |
| Adjectives and sentences | 54–64 | い/な adjectives, comparison, あります/います, giving and receiving, 〜てあげる/くれる/もらう |
| Vocabulary | 65–77 | Seven themed word lists, katakana, い/な adjective tables |
| Kanji | 78–83 | Six tables covering the N5 kanji with readings and everyday words |
| Strategy | 84–88 | Reading and listening technique, the 49-point grammar cheat sheet |
| Mock test | 89–95 | 20 vocabulary, 15 grammar, 4 reading, 5 listening questions with answer key and explanations |
| Drills and answers | 96–98 | Answer key for the seven practice drills |

## Rebuild

Requirements: Python 3.11+, Chromium for Playwright.

```bash
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium

python3 reports/furigana.py      # add readings to bare kanji (edits the .txt in place)
python3 reports/build_book.py    # manuscript -> reports/jlpt-n5-bangla.html
python3 reports/export_pdf.py    # HTML -> exports/jlpt-n5-bangla.pdf
```

`build_book.py` prints the page count and furigana group count; a healthy build
of this version is 98 pages. The PDF is printed from the HTML with the CSS page
size, so the page count of both must match.

## Repository layout

```
reports/jlpt-n5-bangla.txt   manuscript: sections separated by ===, # for pages, @... for layout
reports/build_book.py        markup -> HTML (contents page, footers and page numbers are generated)
reports/furigana.py          adds 漢字《かんじ》 readings, with a curated override list
reports/book.css             A4 page layout, fonts, ruby styling
reports/assets/              Noto Sans Bengali and Noto Sans JP (SIL Open Font License)
reports/jlpt-n5-bangla.html  generated, do not edit by hand
exports/jlpt-n5-bangla.pdf   final book
```

## Editing the manuscript

- `===` starts a new page; the next line holds flags such as `@compact+toc`.
- `# ` is the page title, `## ` a sub-heading, `! ` a lead line, `!! ` a trap box,
  `> ` a note box, `| ... |` a table row.
- Furigana is written inline as `漢字《かんじ》`. The kanji tables and the mock
  test are already annotated, so `furigana.py` skips them.
- Page numbers in the contents, footers and cross-references are generated;
  page ranges quoted in the study plan (page 7) are written by hand and must be
  updated whenever pages are added or removed.

## Licence

Text and layout: author's own work. Fonts are distributed under the SIL Open
Font License; the licence files sit next to them in `reports/assets/`.
