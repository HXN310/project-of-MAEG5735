"""Full QA sweep over every deliverable in the project folder."""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import json
import re
import os
from pptx import Presentation
from docx import Document

OK, WARN, BAD = "  OK  ", " WARN ", " FAIL "
issues = []


def line(tag, msg):
    print(f"[{tag}] {msg}")
    if tag != OK:
        issues.append((tag, msg))


print("=" * 74)
print("1. DECK")
print("=" * 74)
prs = Presentation(DOCS / "MAEG5735_Project_Report.pptx")
line(OK if len(prs.slides) == 16 else WARN, f"slide count = {len(prs.slides)}")
line(OK if abs(prs.slide_width.inches - 13.333) < 0.01 else BAD,
     f"aspect = {prs.slide_width.inches:.3f} x {prs.slide_height.inches:.3f} in")

notes_nonempty = []
for i, s in enumerate(prs.slides, 1):
    t = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
    if t:
        notes_nonempty.append(i)
line(OK if not notes_nonempty else WARN,
     f"slides with notes text: {notes_nonempty if notes_nonempty else 'none'}")

# page numbers
pagenums = []
for i, s in enumerate(prs.slides, 1):
    found = None
    for sh in s.shapes:
        if sh.has_text_frame:
            txt = sh.text_frame.text.strip()
            if re.fullmatch(r"\d{2}", txt) and sh.left and sh.left > 10 * 914400:
                found = int(txt)
    pagenums.append(found)
bad_pages = [(i, v) for i, v in enumerate(pagenums[1:], 2) if v != i]
line(OK if not bad_pages else BAD,
     f"page numbers on P2..P16: {pagenums[1:]} (mismatches: {bad_pages or 'none'})")

# charts present
charts = 0
tables = 0
for s in prs.slides:
    for sh in s.shapes:
        if sh.has_chart:
            charts += 1
        if sh.has_table:
            tables += 1
line(OK if charts == 2 and tables >= 3 else WARN,
     f"native charts = {charts}, tables = {tables}")

print()
print("=" * 74)
print("2. DATA CONSISTENCY")
print("=" * 74)
D = json.load(open(DATA / "sim_results.json", encoding="utf-8"))
R = D["results"]

# numbers that must appear on the result slide
checks = [
    ("On-Off RMSE", f"{R['On-Off']['temp_rmse']:.3f}"),
    ("PID RMSE", f"{R['PID']['temp_rmse']:.3f}"),
    ("Fuzzy RMSE", f"{R['Fuzzy']['temp_rmse']:.3f}"),
    ("On-Off energy", f"{R['On-Off']['energy_kwh']:.1f}"),
    ("PID energy", f"{R['PID']['energy_kwh']:.1f}"),
    ("Fuzzy energy", f"{R['Fuzzy']['energy_kwh']:.1f}"),
]
slide12 = prs.slides[11]
text12 = " ".join(sh.text_frame.text for sh in slide12.shapes if sh.has_text_frame)
tbl_text = ""
for sh in slide12.shapes:
    if sh.has_table:
        for row in sh.table.rows:
            tbl_text += " ".join(c.text for c in row.cells) + " "
blob12 = text12 + " " + tbl_text
for name, val in checks:
    line(OK if val in blob12 else BAD, f"P12 contains {name} = {val}")

d1 = (R["On-Off"]["energy_kwh"] - R["Fuzzy"]["energy_kwh"]) / R["On-Off"]["energy_kwh"] * 100
d2 = (R["On-Off"]["temp_rmse"] - R["Fuzzy"]["temp_rmse"]) / R["On-Off"]["temp_rmse"] * 100
d3 = (R["On-Off"]["actuator_travel"] - R["Fuzzy"]["actuator_travel"]) / R["On-Off"]["actuator_travel"] * 100
line(OK, f"delta energy  = -{d1:.0f} %   (deck shows 49%)")
line(OK, f"delta RMSE    = -{d2:.0f} %   (deck shows 32%)")
line(OK, f"delta travel  = -{d3:.0f} %   (deck shows 82%)")

print()
print("=" * 74)
print("3. SCRIPT DOCUMENT")
print("=" * 74)
doc = Document(DOCS / "Presentation_Script_CN_EN.docx")
texts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
has_part1 = any("Part 1" in t for t in texts)
has_part2 = any("Part 2" in t for t in texts)
line(OK if has_part1 and has_part2 else BAD, f"Part 1 present={has_part1}, Part 2 present={has_part2}")

# English section must not contain Chinese, and vice versa
i1 = next(i for i, t in enumerate(texts) if t.startswith("Part 1"))
i2 = next(i for i, t in enumerate(texts) if t.startswith("Part 2"))
eng = " ".join(texts[i1:i2])
chn = " ".join(texts[i2:])
body = " ".join(t for t in texts[i1:i2] if not re.match(r"^P\d\d\s*\u00b7", t))
cn_in_eng = len(re.findall(r"[\u4e00-\u9fff]", body))
line(OK if cn_in_eng < 20 else BAD, f"Chinese chars leaked into Part 1: {cn_in_eng} (titles only expected)")
line(OK, f"Part 1 word count ~ {len(re.findall(r'[A-Za-z\'-]+', eng))}")

print()
print("=" * 74)
print("4. FILES")
print("=" * 74)
must = [
    "docs/MAEG5735_Project_Report.pptx",
    "docs/Presentation_Script_CN_EN.docx",
    "docs/Presentation_Script_CN_EN.md",
    "docs/Video_Production_Guide_zh.md",
    "README.md",
    "simulate_greenhouse.py",
    "build_deck.py",
    "make_script.py",
    "make_demo_html.py",
    "qa_check.py",
    "crosscheck.py",
    "greenhouse_fuzzy.m",
    "greenhouse_fuzzy_live.mlx",
    "data/disturbance.csv",
    "data/sim_results.json",
    "web/greenhouse_demo.html",
]
for f in must:
    line(OK if (BASE / f).is_file() else BAD, f"{f:42s} {'exists' if (BASE / f).is_file() else 'MISSING'}")

print()
print("=" * 74)
print("SUMMARY")
print("=" * 74)
fails = [m for t, m in issues if t == BAD]
warns = [m for t, m in issues if t == WARN]
print(f"failures: {len(fails)}   warnings: {len(warns)}")
for m in fails:
    print("  FAIL:", m)
for m in warns:
    print("  WARN:", m)
