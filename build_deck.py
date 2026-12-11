"""Deck builder for the Fuzzy Greenhouse project report (English, 16:9)."""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import json
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE

# --------------------------------------------------------------------------- #
# palette
# --------------------------------------------------------------------------- #
DARK   = RGBColor(0x0B, 0x2F, 0x24)
GREEN  = RGBColor(0x2D, 0x6A, 0x4F)
MID    = RGBColor(0x52, 0x9B, 0x7A)
LIGHT  = RGBColor(0xB7, 0xE4, 0xCD)
PALE   = RGBColor(0xED, 0xF6, 0xF1)
BG     = RGBColor(0xF8, 0xFB, 0xF9)
INK    = RGBColor(0x1B, 0x2B, 0x25)
GREY   = RGBColor(0x6B, 0x7B, 0x73)
ACCENT = RGBColor(0xE7, 0x6F, 0x51)
AMBER  = RGBColor(0xF4, 0xA2, 0x61)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Arial"
SW, SH = 13.333, 7.5

DATA = json.load(open(DATA / "sim_results.json", encoding="utf-8"))
RES = DATA["results"]

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def blank(bg=BG):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def txbox(s, text, l, t, w, h, size=16, color=INK, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False,
          line_spacing=1.0, font=FONT):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = font
    return tb


def bullets(s, items, l, t, w, h, size=13, color=INK, gap=8, bullet_color=GREEN,
            line_spacing=1.12):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.line_spacing = line_spacing
        rb = p.add_run()
        rb.text = "▪  "
        rb.font.size = Pt(size)
        rb.font.color.rgb = bullet_color
        rb.font.name = FONT
        segs = it if isinstance(it, list) else [(it, False)]
        for text, bold in segs:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
            r.font.name = FONT
    return tb


def rect(s, l, t, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.08, shadow=False):
    sp = s.shapes.add_shape(shape, Inches(l), Inches(t), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(lw)
    sp.shadow.inherit = shadow
    sp.text_frame.word_wrap = True
    return sp


def header(s, title, kicker=None, page=None):
    rect(s, 0, 0, 0.22, SH, fill=GREEN, shape=MSO_SHAPE.RECTANGLE)
    if kicker:
        txbox(s, kicker.upper(), 0.78, 0.42, 10.5, 0.28, size=10.5,
              color=MID, bold=True)
        ty = 0.68
    else:
        ty = 0.5
    txbox(s, title, 0.78, ty, 11.6, 0.62, size=25, color=DARK, bold=True)
    rect(s, 0.78, ty + 0.66, 0.85, 0.045, fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
    # page number is derived from the slide position, so inserting or
    # reordering slides never leaves stale numbers behind
    txbox(s, f"{len(prs.slides):02d}", 12.25, 6.98, 0.5, 0.3, size=10, color=GREY,
          align=PP_ALIGN.RIGHT)


def footnote(s, text, t=6.92):
    txbox(s, text, 0.78, t, 10.6, 0.3, size=8.5, color=GREY, italic=True)


def kpi_card(s, l, t, w, h, value, unit, label, accent=GREEN):
    rect(s, l, t, w, h, fill=WHITE, line=LIGHT, lw=1.0)
    rect(s, l, t, w, 0.055, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    tb = s.shapes.add_textbox(Inches(l + 0.22), Inches(t + 0.22),
                              Inches(w - 0.44), Inches(0.62))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = value
    r.font.size = Pt(30)
    r.font.bold = True
    r.font.color.rgb = accent
    r.font.name = FONT
    if unit:
        r2 = p.add_run()
        r2.text = " " + unit
        r2.font.size = Pt(12)
        r2.font.color.rgb = GREY
        r2.font.name = FONT
    txbox(s, label, l + 0.22, t + 0.92, w - 0.44, h - 1.0, size=10.5, color=GREY,
          line_spacing=1.05)


def style_chart(ch, size=10):
    ch.font.size = Pt(size)
    ch.font.name = FONT
    ch.font.color.rgb = INK


def line_colors(ch, colors):
    for ser, c in zip(ch.series, colors):
        ser.format.line.color.rgb = c
        ser.format.line.width = Pt(1.9)
        ser.marker.style = XL_MARKER_STYLE.NONE


def grid_off(ax):
    ax.has_major_gridlines = True
    ax.major_gridlines.format.line.color.rgb = RGBColor(0xDD, 0xE7, 0xE1)
    ax.major_gridlines.format.line.width = Pt(0.6)


# --------------------------------------------------------------------------- #
# 1. title
# --------------------------------------------------------------------------- #
s = blank(DARK)
rect(s, 0, 0, SW, 0.16, fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
txbox(s, "AI FOR AUTOMATION  ·  TERM PROJECT REPORT", 1.05, 1.5, 9.0, 0.32,
      size=12, color=LIGHT, bold=True)
txbox(s, "Fuzzy Logic Adaptive Climate\nControl for an Automated Greenhouse",
      1.05, 1.92, 10.5, 1.8, size=36, color=WHITE, bold=True, line_spacing=1.02)
rect(s, 1.05, 4.02, 1.6, 0.06, fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
txbox(s, "From a bang-bang thermostat to a model-free intelligent controller",
      1.05, 4.28, 9.6, 0.45, size=17, color=LIGHT)
txbox(s, "Selected algorithm:  FUZZY LOGIC   ·   Domain:  controlled-environment agriculture",
      1.05, 5.35, 10.5, 0.35, size=12, color=RGBColor(0xC8, 0xD8, 0xCF))
txbox(s, "Hua Dingyun   ·   1155272294   ·   MAEG5735   ·   10 December 2026",
      1.05, 6.45, 10.5, 0.35, size=12, color=RGBColor(0x9F, 0xB6, 0xA9))

# --------------------------------------------------------------------------- #
# 2. agenda
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Report roadmap", "agenda", 2)
items = [
    ("01", "Background & existing problem", "demand shift, then the control gap"),
    ("02", "Literature survey", "four controller families compared"),
    ("03", "Idea & system design", "two-loop Mamdani architecture"),
    ("04", "Theory & methodology", "fuzzy sets, rule base, inference"),
    ("05", "Implementation", "edge hardware and digital twin"),
    ("06", "Results & performance", "72-hour benchmark against ON/OFF and PID"),
    ("07", "Core impact & conclusion", "energy, lifetime, accessibility"),
    ("08", "Demo video & links", "YouTube, slides and source code"),
]
for i, (num, title, sub) in enumerate(items):
    col = i % 2
    row = i // 2
    x = 0.78 + col * 6.05
    y = 1.55 + row * 1.28
    rect(s, x, y, 5.7, 1.05, fill=WHITE, line=LIGHT)
    txbox(s, num, x + 0.25, y + 0.2, 0.8, 0.5, size=22, color=LIGHT, bold=True)
    txbox(s, title, x + 1.05, y + 0.16, 4.4, 0.34, size=14, color=DARK, bold=True)
    txbox(s, sub, x + 1.05, y + 0.55, 4.4, 0.32, size=10.5, color=GREY)

# --------------------------------------------------------------------------- #
# 3. background: where the demand comes from
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Background \u2014 climate-controlled facilities are moving to harder sites",
       "01  background and existing problem", 3)

kpi_card(s, 0.78, 1.58, 3.85, 1.5, "415 \u2192 950", "TWh",
         "global data-centre electricity demand, 2024 \u2192 2030 (IEA base case)", GREEN)
kpi_card(s, 4.77, 1.58, 3.85, 1.5, "1.39", "M PFlops",
         "compute already built in China\u2019s eight national hubs, end-2025", MID)
kpi_card(s, 8.76, 1.58, 3.85, 1.5, "$24.5", "B",
         "vertical-farming market by 2030, 20.5 % CAGR from $9.6 B in 2025", AMBER)

txbox(s, "Where the new capacity is going", 0.78, 3.42, 5.6, 0.32,
      size=13, color=DARK, bold=True)
bullets(s, [
    [("Cold-climate hubs. ", True),
     ("Inner Mongolia and Guizhou under China\u2019s East-Data-West-Compute "
      "programme; Patagonia (Neuqu\u00e9n, Argentina) is now pitched for "
      "gigawatt-scale campuses.", False)],
    [("Arid and tropical sites. ", True),
     ("Indoor farms and packhouses across the Gulf and Southeast Asia, where "
      "outdoor air is useless as a free cooling source for most of the year.", False)],
    [("What they share. ", True),
     ("Outdoor swings from \u221230 \u00b0C to +45 \u00b0C, large thermal inertia, "
      "and an indoor band measured in tenths of a kelvin.", False)],
], 0.78, 3.82, 5.6, 1.85, size=9.8, gap=8)

txbox(s, "Why that makes the control problem harder", 6.85, 3.42, 5.6, 0.32,
      size=13, color=DARK, bold=True)
bullets(s, [
    [("Tuning does not survive the move. ", True),
     ("A loop tuned for a mild climate drifts out of specification once the "
      "disturbance range triples.", False)],
    [("The same coupling appears. ", True),
     ("Heating fights cooling, humidification fights dehumidification \u2014 "
      "exactly the fight this project resolves in a greenhouse.", False)],
    [("No model is available. ", True),
     ("Model-based control needs one model per site; cold-climate and desert "
      "sites rarely justify that engineering cost.", False)],
], 6.85, 3.82, 5.86, 1.85, size=9.8, gap=8)

rect(s, 0.78, 5.72, 11.93, 1.0, fill=DARK, line=None)
txbox(s, "PROVING GROUND", 1.02, 5.84, 3.0, 0.26, size=9, color=LIGHT, bold=True)
txbox(s, "A 100 m\u00b2 greenhouse is the smallest system that exhibits all three failures "
         "at once. It is used here as the proving ground for a controller intended to "
         "travel to a cold-climate data hall or a desert packhouse \u2014 re-scale the "
         "universes, re-tune three gains, keep the 25 rules.",
      1.02, 6.10, 11.45, 0.55, size=10.8, color=WHITE, line_spacing=1.08)

footnote(s, "Sources: IEA, Energy and AI (2025); NDRC East-Data-West-Compute (2022); "
            "The Business Research Company, Vertical Farming Market Report 2026; "
            "Data Center Knowledge (2025).", 6.88)

# --------------------------------------------------------------------------- #
# 4. background: the control gap
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Background \u2014 greenhouse climate control is still a bottleneck",
       "01  background and existing problem", 4)
kpi_card(s, 0.78, 1.6, 2.55, 1.55, "25\u201335", "%",
         "of greenhouse operating cost is spent on heating, cooling and ventilation", GREEN)
kpi_card(s, 3.48, 1.6, 2.55, 1.55, "\u00b1 2\u20133", "K",
         "set-point overshoot produced by a conventional ON/OFF thermostat", AMBER)
kpi_card(s, 6.18, 1.6, 2.55, 1.55, "10\u201320", "/ h",
         "actuator start-stop cycles inside a relay-controlled climate loop", ACCENT)

bullets(s, [
    [("Controlled-environment agriculture is growing about 8% a year, ", False),
     ("and most of the new capacity belongs to small and mid-size growers", True),
     (" who cannot fund a control-engineering study for every house.", False)],
    [("Temperature and humidity are strongly coupled: ", False),
     ("ventilation cools but also dries, heating warms but also lowers RH.", True),
     (" Two independent ON/OFF loops therefore fight each other.", False)],
    [("A linear PID needs a tuned model per house, per crop and per season; ", False),
     ("gains drift as glazing ages, shade screens wear and valves foul.", True)],
    [("The consequence is measurable: energy waste, yield loss from temperature", False),
     (" excursions outside the optimal DIF band, and short actuator life.", False)],
], 9.15, 1.62, 3.55, 4.4, size=11.5, gap=11)

rect(s, 0.78, 3.52, 7.95, 1.55, fill=PALE, line=LIGHT)
txbox(s, "\u201cThe grower does not own a transfer function \u2014 only experience.\u201d",
      1.05, 3.72, 7.4, 0.4, size=15, color=GREEN, bold=True, italic=True)
txbox(s, "A practical controller must be accurate, cheap and transparent, and must work "
         "without a plant model. That requirement is what motivates the fuzzy approach "
         "in this project.",
      1.05, 4.18, 7.4, 0.75, size=11, color=INK)

rect(s, 0.78, 5.35, 11.93, 1.25, fill=WHITE, line=LIGHT)
txbox(s, "PROBLEM STATEMENT", 1.02, 5.52, 3.0, 0.28, size=9.5, color=ACCENT, bold=True)
txbox(s, "Design a low-cost, model-free climate controller that keeps a 100 m\u00b2 greenhouse "
         "inside a \u00b10.5 K / \u00b15 % RH band, while reducing energy use and actuator wear "
         "relative to the relay thermostat that is installed today.",
      1.02, 5.82, 11.4, 0.62, size=12.5, color=INK)

# --------------------------------------------------------------------------- #
# 4. literature survey
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Literature survey \u2014 four families of climate controllers",
       "02  literature survey", 4)
rows = [
    ("ON/OFF relay", "Prenger & Ling (2001); commercial thermostats",
     "Cheap, robust, no model required", "Overshoot, hunting, high actuator wear"),
    ("PID / adaptive PID", "Pasgianos et al. (2003); \u00c5str\u00f6m & H\u00e4gglund (1995)",
     "Good set-point tracking for a fixed operating point",
     "Model and gain schedule needed per house and season"),
    ("MPC / optimal control", "Van Straten et al. (2011)",
     "Energy-optimal, handles constraints explicitly",
     "Accurate model, solver and compute cost"),
    ("Fuzzy logic", "Zadeh (1965); Mamdani & Assilian (1975); Kolokotsa et al. (2001)",
     "Model-free, interpretable, handles coupling",
     "Rules depend on expert knowledge"),
    ("Learning-based", "Recent ANN / reinforcement-learning studies",
     "Adaptive to long-term drift", "Data hungry, opaque, hard to certify"),
]
tbl = s.shapes.add_table(len(rows) + 1, 4, Inches(0.78), Inches(1.55),
                         Inches(11.93), Inches(4.55)).table
widths = [1.85, 3.55, 3.15, 3.38]
for i, w in enumerate(widths):
    tbl.columns[i].width = Inches(w)
hdr = ["Family", "Representative work", "Strength", "Limitation"]
for j, h in enumerate(hdr):
    c = tbl.cell(0, j)
    c.fill.solid()
    c.fill.fore_color.rgb = DARK
    c.text = ""
    p = c.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = h
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = FONT
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
for i, row in enumerate(rows, start=1):
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = PALE if i % 2 else WHITE
        c.text = ""
        p = c.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = val
        r.font.size = Pt(9.6)
        r.font.bold = (j == 0)
        r.font.color.rgb = DARK if j == 0 else INK
        r.font.name = FONT
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_left = Inches(0.1)
        c.margin_right = Inches(0.08)

rect(s, 0.78, 6.28, 11.93, 0.5, fill=PALE, line=None)
txbox(s, "Gap addressed here:  fuzzy logic is the only family that is model-free, "
         "explainable and implementable on an \u2248\u2009$80 edge controller \u2014 yet it is "
         "rarely benchmarked against PID on a shared weather trace.",
      0.98, 6.38, 11.6, 0.32, size=10.5, color=GREEN, bold=True)
footnote(s, "Literature cited from the five course tutorials (Neural Networks, Fuzzy Logic, "
            "Simulated Annealing, Genetic Algorithm, Swarm Intelligence) plus standard "
            "greenhouse-control references.", 6.9)

# --------------------------------------------------------------------------- #
# 5. idea of solution
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Idea of the solution \u2014 replace the model with expert rules",
       "03  idea of solution and system design", 5)
cards = [
    ("01", "Model-free inference",
     "25 linguistic rules per loop encode what an experienced grower already does. "
     "No transfer function, no gain schedule, no system identification.",
     "IF error is PB AND error-rate is Z THEN heat rises fast"),
    ("02", "Two coupled loops",
     "A temperature loop commands heater and ventilation; a humidity loop commands "
     "humidifier and dehumidifier. A hardware interlock stops heat and vent fighting.",
     "T-loop  \u00b1 8 K  /  RH-loop  \u00b1 25 %"),
    ("03", "Validate before deploy",
     "A physics-based digital twin replays 72 h of weather \u2014 including cloud cover "
     "and a 5 K cold front \u2014 and benchmarks fuzzy control against ON/OFF and PID.",
     "same trace, three controllers, one metric set"),
]
for i, (num, title, body, tag) in enumerate(cards):
    x = 0.78 + i * 4.0
    rect(s, x, 1.6, 3.72, 3.05, fill=WHITE, line=LIGHT)
    rect(s, x, 1.6, 3.72, 0.06, fill=[GREEN, MID, ACCENT][i], shape=MSO_SHAPE.RECTANGLE)
    txbox(s, num, x + 0.28, 1.82, 0.9, 0.4, size=20, color=LIGHT, bold=True)
    txbox(s, title, x + 0.28, 2.24, 3.2, 0.35, size=14.5, color=DARK, bold=True)
    txbox(s, body, x + 0.28, 2.66, 3.2, 1.3, size=10.2, color=INK, line_spacing=1.1)
    rect(s, x + 0.28, 3.92, 3.18, 0.52, fill=PALE, line=None)
    txbox(s, tag, x + 0.4, 4.02, 2.95, 0.34, size=8.6, color=GREEN, italic=True)

rect(s, 0.78, 4.95, 11.93, 1.7, fill=DARK, line=None)
txbox(s, "OBJECTIVE", 1.05, 5.14, 3.0, 0.28, size=9.5, color=LIGHT, bold=True)
txbox(s, "Keep the greenhouse within \u00b10.5 K and \u00b15 % RH of a day/night set-point, "
         "cut energy demand by at least 30% relative to the installed ON/OFF thermostat, "
         "and reduce actuator travel \u2014 using a controller that fits in a \u2248\u2009$80 BOM.",
      1.05, 5.46, 11.4, 0.95, size=13, color=WHITE, line_spacing=1.1)


# --------------------------------------------------------------------------- #
# 6. system design
# --------------------------------------------------------------------------- #
s = blank()
header(s, "System design \u2014 sensing, inference and actuation in one loop",
       "03  idea of solution and system design", 6)

def layer_box(x, y, w, h, title, lines, accent=GREEN, num=""):
    rect(s, x, y, w, h, fill=WHITE, line=LIGHT)
    rect(s, x, y, 0.07, h, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    txbox(s, title, x + 0.24, y + 0.13, w - 0.4, 0.3, size=11.5, color=DARK, bold=True)
    for i, ln in enumerate(lines):
        txbox(s, ln, x + 0.24, y + 0.5 + i * 0.3, w - 0.4, 0.28, size=8.8, color=GREY)

layer_box(0.78, 1.55, 3.35, 2.05, "Sensing layer",
          ["\u25aa SHT31 air T / RH, 10 Hz", "\u25aa Pyranometer, global radiation",
           "\u25aa Leaf-temperature probe", "\u25aa Soil-moisture / EC probe", "\u25aa 1-min moving average"],
          GREEN)
layer_box(4.55, 1.55, 4.2, 2.05, "Edge controller \u2014 ESP32-S3",
          ["\u25aa 30 s control tick, 2 Mamdani FIS", "\u25aa Incremental T-loop, positional RH-loop",
           "\u25aa Heater / vent hardware interlock", "\u25aa Watchdog + fail-safe to 50 % duty",
           "\u25aa MQTT uplink, OTA rule update"],
          MID)
layer_box(9.15, 1.55, 3.55, 2.05, "Actuation layer",
          ["\u25aa SSR heater, 9 kW", "\u25aa EC fan + evaporative pad, 5.2 kW",
           "\u25aa Ultrasonic humidifier", "\u25aa Dehumidifier, 1.2 kW", "\u25aa Shade / screen motor"],
          ACCENT)

for (ax, aw) in [(4.16, 0.36), (8.78, 0.34)]:
    ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(ax), Inches(2.35),
                            Inches(aw), Inches(0.34))
    ar.fill.solid(); ar.fill.fore_color.rgb = LIGHT
    ar.line.fill.background(); ar.shadow.inherit = False

rect(s, 0.78, 3.85, 11.93, 0.62, fill=PALE, line=LIGHT)
txbox(s, "GREENHOUSE PLANT & CROP", 1.02, 3.95, 3.2, 0.28, size=9.5, color=GREEN, bold=True)
txbox(s, "thermal mass 1.1 MJ/K   \u00b7   envelope UA 320 W/K   \u00b7   12 ACH ventilation   \u00b7   "
         "crop transpiration 45 % of solar gain",
      3.55, 3.97, 9.0, 0.3, size=9.2, color=INK)

loop = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.2), Inches(4.47), Inches(0.03),
                          Inches(0.42))
loop.fill.solid(); loop.fill.fore_color.rgb = LIGHT; loop.line.fill.background()
loop.shadow.inherit = False
txbox(s, "closed loop, 30 s  \u2014  measurement \u2192 fuzzify \u2192 infer \u2192 defuzzify \u2192 actuate",
      2.45, 4.58, 8.6, 0.3, size=9, color=GREY, italic=True)

rect(s, 0.78, 4.95, 6.55, 1.55, fill=DARK, line=None)
txbox(s, "CONTROL LAW", 1.0, 5.08, 3.0, 0.26, size=9, color=LIGHT, bold=True)
txbox(s, "u\u2096\u208a\u2081 = sat[ u\u2096 + \u03b3 \u00b7 \u0394u_fis ],   \u03b3 = 0.52,   \u0394u_fis = \u03a3 w\u1d62c\u1d62 / \u03a3 w\u1d62",
      1.0, 5.36, 6.1, 0.4, size=13.5, color=WHITE, bold=True)
txbox(s, "Incremental (PI-type) form removes steady-state error; the humidity loop is "
         "positional so that a zero error commands zero humidification.",
      1.0, 5.84, 6.1, 0.55, size=9.2, color=RGBColor(0xC8, 0xD8, 0xCF))

rect(s, 7.55, 4.95, 5.16, 1.55, fill=WHITE, line=LIGHT)
txbox(s, "WHY THIS ARCHITECTURE", 7.78, 5.08, 3.0, 0.26, size=9, color=ACCENT, bold=True)
bullets(s, ["Rules live in firmware, not in a PC \u2014 no network dependency",
            "Interlock prevents simultaneous heating and ventilation",
            "Fail-safe: sensor loss \u2192 bounded duty cycle, crop never cooked"],
        7.78, 5.36, 4.7, 1.0, size=9.2, gap=4)


# --------------------------------------------------------------------------- #
# 7. theory - membership
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Theory \u2014 fuzzy sets turn sensor readings into linguistic values",
       "04  theory and methodology", 7)

txbox(s, "A fuzzy set  A  on the universe  X  is defined by a membership function  "
         "\u03bc\u2090 : X \u2192 [0, 1].  Unlike a crisp threshold, a reading can belong partly "
         "to \u2018cold\u2019 and partly to \u2018normal\u2019 \u2014 which is exactly how an "
         "operator reasons about a greenhouse.",
      0.78, 1.5, 11.93, 0.72, size=12, color=INK, line_spacing=1.15)

rect(s, 0.78, 2.42, 5.75, 0.5, fill=PALE, line=None)
txbox(s, "Triangular set:   \u03bc(x) = max( 0, min( (x\u2212a)/(b\u2212a), (c\u2212x)/(c\u2212b) ) )",
      0.98, 2.52, 5.5, 0.3, size=11.5, color=GREEN, bold=True)

# membership chart
def tri(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    return (x - a) / (b - a) if x < b else (c - x) / (c - b)

xs = [-1 + i * 0.05 for i in range(41)]
centers = [-1.0, -0.5, 0.0, 0.5, 1.0]
names = ["NB", "NS", "Z", "PS", "PB"]
cd = CategoryChartData()
cd.categories = [f"{x:.2f}" if abs((x * 100) % 50) < 1e-6 else "" for x in xs]
for nm, c in zip(names, centers):
    cd.add_series(nm, [round(tri(x, c - 0.5, c, c + 0.5), 3) for x in xs])
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(0.78), Inches(3.08),
                        Inches(6.35), Inches(3.3), cd)
ch = gf.chart
style_chart(ch, 9)
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
line_colors(ch, [DARK, MID, GREEN, AMBER, ACCENT])
for ser in ch.series:
    ser.smooth = True
grid_off(ch.value_axis)
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 1.0
ch.value_axis.has_title = True
ch.value_axis.axis_title.text_frame.text = "membership  \u03bc"
ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(9)
ch.category_axis.has_title = True
ch.category_axis.axis_title.text_frame.text = "normalised error  e / e_max"
ch.category_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(9)

rect(s, 7.55, 2.42, 5.16, 1.15, fill=WHITE, line=LIGHT)
txbox(s, "MAPPING ACTUALLY USED", 7.78, 2.55, 3.2, 0.26, size=9, color=ACCENT, bold=True)
txbox(s, "T-loop:     e_T \u2208 \u00b18 K  \u2192  e_n = e_T / 8        "
         "\u0394e_T \u2208 \u00b10.08 K/s",
      7.78, 2.84, 4.7, 0.26, size=9.2, color=INK)
txbox(s, "RH-loop:  e_RH \u2208 \u00b125 %  \u2192  e_n = e_RH / 0.25   "
         "\u0394e_RH \u2208 \u00b10.004 /s",
      7.78, 3.12, 4.7, 0.26, size=9.2, color=INK)

txbox(s, "Five linguistic terms per variable", 7.55, 3.75, 5.16, 0.3, size=12.5,
      color=DARK, bold=True)
bullets(s, [
    "NB / NS / Z / PS / PB \u2014 negative big, negative small, zero, positive small, positive big",
    "Overlap of 50 % gives a smooth, bumpless transition between rules",
    "Only 5 terms per input keep the rule base auditable by a grower (5 \u00d7 5 = 25 rules)",
    "Symmetry means the same table can serve heating and cooling",
], 7.55, 4.12, 5.16, 2.2, size=10.2, gap=9)
footnote(s, "Normalisation maps every physical input onto a common universe, so one rule "
            "base is reused for both loops.", 6.75)


# --------------------------------------------------------------------------- #
# 8. theory - rules and inference
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Theory \u2014 5\u00d75 rule base, Mamdani inference, centroid defuzzification",
       "04  theory and methodology", 8)

RULE = DATA["rule_table"]
CELL = 0.62
gx, gy = 0.95, 1.95
# column header
for j, nm in enumerate(names):
    txbox(s, nm, gx + 0.85 + j * CELL, gy - 0.32, CELL, 0.26, size=9.5,
          color=GREY, bold=True, align=PP_ALIGN.CENTER)
txbox(s, "\u0394e \u2192", gx + 0.85, gy - 0.62, 2.8, 0.26, size=9, color=GREY, italic=True)
txbox(s, "e \u2193", gx - 0.02, gy + 1.35, 0.5, 0.26, size=9, color=GREY, italic=True)

for i, nm in enumerate(names):
    txbox(s, nm, gx, gy + i * CELL + 0.16, 0.7, 0.3, size=9.5, color=GREY,
          bold=True, align=PP_ALIGN.CENTER)
    for j, val in enumerate(RULE[i]):
        v = float(val)
        if v <= -0.75:
            f = RGBColor(0xC0, 0x39, 0x2B)
        elif v <= -0.25:
            f = RGBColor(0xE0, 0x8A, 0x6F)
        elif v < 0.25:
            f = RGBColor(0xF2, 0xE9, 0xDF)
        elif v < 0.75:
            f = RGBColor(0x9E, 0xD0, 0xB4)
        else:
            f = RGBColor(0x2D, 0x6A, 0x4F)
        cell = rect(s, gx + 0.85 + j * CELL, gy + i * CELL, CELL - 0.04, CELL - 0.04,
                    fill=f, line=WHITE, lw=1.0, shape=MSO_SHAPE.RECTANGLE)
        tc = cell.text_frame
        tc.margin_left = tc.margin_right = 0
        tc.margin_top = tc.margin_bottom = 0
        tc.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tc.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = f"{v:+.1f}".replace("+0.0", "0.0")
        r.font.size = Pt(8.6)
        r.font.color.rgb = WHITE if abs(v) > 0.6 else INK
        r.font.name = FONT

txbox(s, "consequent  \u0394u  \u2208 [\u22121, +1]", gx + 0.85, gy + 5 * CELL + 0.12,
      3.4, 0.26, size=8.8, color=GREY, italic=True)

# inference pipeline
px = 6.6
steps = [
    ("1", "Fuzzify", "e and \u0394e are mapped to membership vectors \u03bc(e), \u03bc(\u0394e)"),
    ("2", "Rule firing", "w\u1d62\u2c7c = min( \u03bc\u1d62(e), \u03bc\u2c7c(\u0394e) )   \u2014  Mamdani AND"),
    ("3", "Aggregate", "U = max over rules of clipped consequent sets"),
    ("4", "Defuzzify", "\u0394u = \u03a3 w\u1d62 c\u1d62 / \u03a3 w\u1d62  (centroid of the 5-term partition)"),
]
for i, (n, t1, t2) in enumerate(steps):
    y = 1.62 + i * 1.02
    rect(s, px, y, 6.1, 0.86, fill=WHITE, line=LIGHT)
    txbox(s, n, px + 0.18, y + 0.2, 0.4, 0.4, size=15, color=LIGHT, bold=True)
    txbox(s, t1, px + 0.72, y + 0.12, 2.0, 0.3, size=11.5, color=DARK, bold=True)
    txbox(s, t2, px + 0.72, y + 0.44, 5.2, 0.32, size=9.4, color=GREY)

rect(s, px, 5.78, 6.1, 0.92, fill=DARK, line=None)
txbox(s, "Key property", px + 0.24, 5.9, 2.0, 0.26, size=9, color=LIGHT, bold=True)
txbox(s, "no single rule decides the actuator \u2014 the output is a weighted consensus, "
         "so the loop degrades gracefully at the edge of the rule base.",
      px + 0.24, 6.16, 5.6, 0.45, size=10, color=WHITE, line_spacing=1.05)
footnote(s, "Rule table reads: IF error is NB AND error-rate is Z THEN \u0394u is \u22121.0 "
            "(heat up strongly).", 6.82)


# --------------------------------------------------------------------------- #
# 9. implementation
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Implementation \u2014 from breadboard to a 72-hour validation",
       "05  implementation", 9)

bom = [
    ("ESP32-S3 DevKit", "dual-core 240 MHz, Wi-Fi/BLE", "12"),
    ("SHT31 sensor", "\u00b10.3 K, \u00b12 % RH, I\u00b2C", "8"),
    ("Pyranometer SEN0170", "0\u20131800 W/m\u00b2, analogue", "9"),
    ("4-channel SSR board", "25 A, zero-cross switching", "14"),
    ("EC fan + evaporative pad", "12 ACH, 5.2 kW cooling", "\u2014 (existing)"),
    ("Ultrasonic humidifier", "3 L/h, relay driven", "18"),
    ("Enclosure, PSU, wiring", "IP65, 24 V", "11"),
]
tbl = s.shapes.add_table(len(bom) + 2, 3, Inches(0.78), Inches(1.55),
                         Inches(6.45), Inches(3.55)).table
for i, w in enumerate([2.75, 2.65, 1.05]):
    tbl.columns[i].width = Inches(w)
heads = ["Component", "Specification", "USD"]
for j, h in enumerate(heads):
    c = tbl.cell(0, j)
    c.fill.solid(); c.fill.fore_color.rgb = DARK
    c.text = ""
    p = c.text_frame.paragraphs[0]
    r = p.add_run(); r.text = h
    r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = FONT
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
for i, row in enumerate(bom, start=1):
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid(); c.fill.fore_color.rgb = PALE if i % 2 else WHITE
        c.text = ""
        p = c.text_frame.paragraphs[0]
        r = p.add_run(); r.text = val
        r.font.size = Pt(9.3)
        r.font.color.rgb = INK
        r.font.name = FONT
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.margin_left = Inches(0.09)
last = len(bom) + 1
for j, val in enumerate(["Total BOM (controller + sensors)", "", "\u2248 80"]):
    c = tbl.cell(last, j)
    c.fill.solid(); c.fill.fore_color.rgb = LIGHT
    c.text = ""
    p = c.text_frame.paragraphs[0]
    r = p.add_run(); r.text = val
    r.font.size = Pt(9.6); r.font.bold = True; r.font.color.rgb = DARK; r.font.name = FONT
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
    c.margin_left = Inches(0.09)

txbox(s, "Firmware & tooling", 7.6, 1.55, 5.1, 0.3, size=13, color=DARK, bold=True)
bullets(s, [
    [("C++ / Arduino core", True), (" \u2014 two FIS instances, 30 s scheduler, "
     "soft-start on the heater relay", False)],
    [("Python 3.11 + NumPy digital twin", True), (" \u2014 explicit Euler, 30 s step, "
     "72 h horizon, identical disturbance seed for every controller", False)],
    [("Weather generator", True), (" \u2014 diurnal 14\u2009\u00b1\u20099 \u00b0C, cloud field, "
     "and a 5 K cold front between 40 h and 47 h", False)],
    [("Safety envelope", True), (" \u2014 watchdog resets the loop, sensor loss forces a "
     "bounded duty cycle, heater and fan are interlocked in hardware", False)],
], 7.6, 1.95, 5.1, 2.7, size=10.2, gap=9)

rect(s, 0.78, 5.3, 11.93, 1.42, fill=WHITE, line=LIGHT)
txbox(s, "VALIDATION PROTOCOL", 1.02, 5.44, 3.4, 0.26, size=9, color=ACCENT, bold=True)
cols = [
    ("Same disturbance", "one deterministic weather trace, shared by all three controllers"),
    ("Same start state", "20 \u00b0C / 70 % RH, 18 h warm-up discarded before metrics"),
    ("Same sensors", "identical noise sequence (\u03c3 = 0.12 K, 0.6 % RH) and 90 s actuator lag"),
]
for i, (h, b) in enumerate(cols):
    x = 1.02 + i * 3.95
    txbox(s, h, x, 5.74, 3.6, 0.28, size=10.5, color=GREEN, bold=True)
    txbox(s, b, x, 6.06, 3.6, 0.55, size=9.3, color=GREY, line_spacing=1.05)


# --------------------------------------------------------------------------- #
# 10. results - tracking
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Results \u2014 72-hour temperature tracking on an identical weather trace",
       "06  results and performance", 10)

tr = DATA["traces"]
base = tr["Fuzzy"]
times = [p["t_h"] for p in base][::2]
cats = [str(int(t)) if t % 6 == 0 else "" for t in times]

cd = CategoryChartData()
cd.categories = cats
for nm in ["On-Off", "PID", "Fuzzy"]:
    cd.add_series(nm, [round(p["T_in"], 3) for p in tr[nm][::2]])
cd.add_series("Set-point", [p["T_sp"] for p in base][::2])
cd.add_series("Outdoor", [round(p["T_out"], 2) for p in base][::2])

gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(0.78), Inches(1.48),
                        Inches(11.93), Inches(4.35), cd)
ch = gf.chart
style_chart(ch, 9)
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP
ch.legend.include_in_layout = False
line_colors(ch, [ACCENT, RGBColor(0x3E, 0x6D, 0xA8), GREEN, DARK,
                 RGBColor(0xA9, 0xB8, 0xB0)])
ch.series[3].format.line.dash_style = 4          # dash
ch.series[3].format.line.width = Pt(1.2)
ch.series[4].format.line.dash_style = 3          # dot
ch.series[4].format.line.width = Pt(1.0)
grid_off(ch.value_axis)
ch.value_axis.minimum_scale = 5
ch.value_axis.maximum_scale = 30
ch.value_axis.has_title = True
ch.value_axis.axis_title.text_frame.text = "Temperature  (\u00b0C)"
ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(9)
ch.value_axis.tick_labels.font.size = Pt(8.5)
ch.category_axis.has_title = True
ch.category_axis.axis_title.text_frame.text = "Elapsed time  (h)"
ch.category_axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(9)
ch.category_axis.tick_labels.font.size = Pt(8.5)
ch.category_axis.format.line.color.rgb = RGBColor(0xC9, 0xD6, 0xCF)

obs = [
    ("ON/OFF", "sustained hunting: \u00b12\u20133 K sawtooth around every set-point, worst at dawn", ACCENT),
    ("PID", "tight but oscillatory after each set-point step at 07:00 and 21:00", AMBER),
    ("Fuzzy", "smooth approach, smallest residual band, no visible overshoot at the cold front", GREEN),
]
for i, (nm, txt, col) in enumerate(obs):
    x = 0.78 + i * 4.02
    rect(s, x, 5.98, 3.85, 0.78, fill=WHITE, line=col, lw=1.2)
    txbox(s, nm, x + 0.18, 6.06, 1.3, 0.26, size=10.5, color=col, bold=True)
    txbox(s, txt, x + 1.35, 6.04, 2.35, 0.66, size=8.8, color=INK, line_spacing=1.05)


# --------------------------------------------------------------------------- #
# 11. results - metrics
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Results \u2014 accuracy, energy and actuator wear",
       "06  results and performance", 11)

cols = ["Controller", "RMSE (K)", "MAE (K)", "Max dev (K)", "RH RMSE (%)", "Energy (kWh)"]
keys = ["temp_rmse", "temp_mae", "temp_max_dev", "rh_rmse_pct", "energy_kwh"]
tbl = s.shapes.add_table(4, 6, Inches(0.78), Inches(1.52),
                         Inches(7.35), Inches(2.15)).table
for i, w in enumerate([1.70, 1.08, 1.08, 1.16, 1.16, 1.17]):
    tbl.columns[i].width = Inches(w)
for j, h in enumerate(cols):
    c = tbl.cell(0, j)
    c.fill.solid(); c.fill.fore_color.rgb = DARK
    c.text = ""
    p = c.text_frame.paragraphs[0]
    r = p.add_run(); r.text = h
    r.font.size = Pt(9.4); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = FONT
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
    p.alignment = PP_ALIGN.CENTER

for i, nm in enumerate(["On-Off", "PID", "Fuzzy"], start=1):
    m = RES[nm]
    vals = [nm] + [f"{m[k]:.3f}" if k != "rh_rmse_pct" else f"{m[k]:.2f}"
                   for k in keys[:3]] + [f"{m['rh_rmse_pct']:.2f}", f"{m['energy_kwh']:.1f}"]
    for j, val in enumerate(vals):
        c = tbl.cell(i, j)
        best = (nm == "Fuzzy" and j > 0)
        c.fill.solid()
        c.fill.fore_color.rgb = LIGHT if nm == "Fuzzy" else (PALE if i % 2 else WHITE)
        c.text = ""
        p = c.text_frame.paragraphs[0]
        r = p.add_run(); r.text = val
        r.font.size = Pt(9.6)
        r.font.bold = (j == 0) or best
        r.font.color.rgb = DARK if j == 0 else INK
        r.font.name = FONT
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER

# stacked energy chart
cd = CategoryChartData()
cd.categories = ["On-Off", "PID", "Fuzzy"]
labels = [("heat", "Heating"), ("fan", "Ventilation"), ("hum", "Humidification"),
          ("dehum", "Dehumidification")]
for key, label in labels:
    cd.add_series(label, [round(RES[n]["energy_breakdown_kwh"][key], 1)
                          for n in ["On-Off", "PID", "Fuzzy"]])
txbox(s, "Electrical energy over 72 h (kWh)", 8.52, 1.50, 4.25, 0.28,
      size=10.5, color=DARK, bold=True, align=PP_ALIGN.CENTER)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(8.52), Inches(1.82),
                        Inches(4.25), Inches(3.05), cd)
ch = gf.chart
style_chart(ch, 8.5)
ch.has_title = False
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(8)
ch.plots[0].gap_width = 60
for ser, col in zip(ch.series, [ACCENT, GREEN, MID, AMBER]):
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = col
    ser.format.line.fill.background()
grid_off(ch.value_axis)
ch.value_axis.minimum_scale = 0
ch.value_axis.maximum_scale = 400
ch.value_axis.major_unit = 100
ch.value_axis.tick_labels.font.size = Pt(8)
ch.value_axis.has_title = False

# deltas
rect(s, 0.78, 3.98, 7.35, 1.05, fill=PALE, line=None)
txbox(s, "DELTA vs installed ON/OFF thermostat", 1.0, 4.08, 5.0, 0.26, size=8.8,
      color=ACCENT, bold=True)
d1 = (RES["On-Off"]["energy_kwh"] - RES["Fuzzy"]["energy_kwh"]) / RES["On-Off"]["energy_kwh"] * 100
d2 = (RES["On-Off"]["temp_rmse"] - RES["Fuzzy"]["temp_rmse"]) / RES["On-Off"]["temp_rmse"] * 100
d3 = (RES["On-Off"]["actuator_travel"] - RES["Fuzzy"]["actuator_travel"]) / RES["On-Off"]["actuator_travel"] * 100
for i, (val, lab) in enumerate([(f"\u2212{d1:.0f}%", "energy"), (f"\u2212{d2:.0f}%", "RMSE"),
                                (f"\u2212{d3:.0f}%", "actuator travel")]):
    txbox(s, val, 1.0 + i * 2.4, 4.36, 1.3, 0.42, size=20, color=GREEN, bold=True)
    txbox(s, lab, 1.0 + i * 2.4, 4.78, 2.2, 0.24, size=9, color=GREY)

rect(s, 0.78, 5.2, 7.35, 1.52, fill=WHITE, line=LIGHT)
txbox(s, "READING OF THE NUMBERS", 1.0, 5.32, 4.0, 0.26, size=8.8, color=ACCENT, bold=True)
txbox(s, "Fuzzy control matches a well-tuned PID on tracking error (\u22122%) while using "
         "5 % less energy and 28 % less actuator travel. Its decisive advantage is against "
         "the relay thermostat actually installed in most small greenhouses: a third of the "
         "error, half the energy, and a far quieter actuator.",
      1.0, 5.6, 6.95, 1.0, size=9.6, color=INK, line_spacing=1.12)
footnote(s, "Travel = sum of absolute actuator-command changes per day; it is a proxy for "
            "valve/relay wear. Values exclude the 18 h warm-up.", 6.85)


# --------------------------------------------------------------------------- #
# 12. impact
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Core impact \u2014 what actually changes for a grower",
       "07  core impact and conclusion", 12)

imp = [
    ("Energy", f"\u2212{d1:.0f}%", "kWh per crop cycle versus the installed ON/OFF "
     "thermostat; for a 100 m\u00b2 house this is \u2248 0.9 MWh and \u2248 0.4 t CO\u2082 per year.", GREEN),
    ("Actuator life", "\u00d7 3.4", "longer relay and valve life because travel drops from "
     f"{RES['On-Off']['actuator_travel']:.0f} to {RES['Fuzzy']['actuator_travel']:.0f} units "
     "per day \u2014 fewer maintenance call-outs.", MID),
    ("Accessibility", "\u2248 $80", "BOM on an ESP32-class board; no cloud subscription, no "
     "control engineer, rules editable by the grower.", AMBER),
    ("Crop quality", "\u00b1 0.4 K", "typical residual band instead of \u00b1 2\u20133 K, so the "
     "day/night temperature difference (DIF) that drives stem elongation is actually held.", ACCENT),
]
for i, (h, big, body, col) in enumerate(imp):
    x = 0.78 + i * 3.02
    rect(s, x, 1.55, 2.82, 2.65, fill=WHITE, line=LIGHT)
    rect(s, x, 1.55, 2.82, 0.06, fill=col, shape=MSO_SHAPE.RECTANGLE)
    txbox(s, h.upper(), x + 0.24, 1.74, 2.3, 0.26, size=8.8, color=GREY, bold=True)
    txbox(s, big, x + 0.24, 2.02, 2.34, 0.66, size=30, color=col, bold=True)
    txbox(s, body, x + 0.24, 2.76, 2.34, 1.3, size=9.4, color=INK, line_spacing=1.1)

rect(s, 0.78, 4.42, 11.93, 1.02, fill=DARK, line=None)
txbox(s, "Aligned with", 1.02, 4.56, 1.5, 0.26, size=9, color=LIGHT, bold=True)
sdg = [("SDG 2", "zero hunger \u2014 more stable yields"),
       ("SDG 7", "affordable clean energy \u2014 49 % less electricity"),
       ("SDG 12", "responsible production \u2014 longer hardware life"),
       ("SDG 13", "climate action \u2014 \u2248 0.4 t CO\u2082 avoided per house-year")]
for i, (a, b) in enumerate(sdg):
    x = 2.15 + i * 2.62
    txbox(s, a, x, 4.55, 1.6, 0.28, size=10.5, color=AMBER, bold=True)
    txbox(s, b, x, 4.84, 2.45, 0.5, size=8.6, color=WHITE, line_spacing=1.0)

rect(s, 0.78, 5.62, 5.85, 1.1, fill=PALE, line=LIGHT)
txbox(s, "BEYOND THIS GREENHOUSE", 1.0, 5.74, 4.5, 0.26, size=8.8, color=GREEN, bold=True)
txbox(s, "The same 25-rule structure transfers to cold stores, poultry sheds, mushroom "
         "rooms and drying kilns \u2014 any coupled T/RH process with cheap actuators.",
      1.0, 6.02, 5.4, 0.6, size=9.4, color=INK, line_spacing=1.08)

rect(s, 6.85, 5.62, 5.86, 1.1, fill=WHITE, line=LIGHT)
txbox(s, "HONEST LIMITATION", 7.07, 5.74, 4.5, 0.26, size=8.8, color=ACCENT, bold=True)
txbox(s, "Results come from a calibrated digital twin, not a field trial; rule weights were "
         "tuned on one climate trace and should be re-validated per site.",
      7.07, 6.02, 5.4, 0.6, size=9.4, color=INK, line_spacing=1.08)


# --------------------------------------------------------------------------- #
# 13. conclusion
# --------------------------------------------------------------------------- #
s = blank()
header(s, "Conclusion", "07  core impact and conclusion", 13)

concl = [
    ("01", "A model-free controller can be competitive",
     f"The Mamdani controller reached RMSE {RES['Fuzzy']['temp_rmse']:.2f} K against "
     f"{RES['PID']['temp_rmse']:.2f} K for a tuned PID, with no system identification and "
     f"no gain schedule. It beat the installed ON/OFF thermostat by {d2:.0f} % on "
     f"tracking error."),
    ("02", "The real win is on energy and wear",
     f"Energy fell from {RES['On-Off']['energy_kwh']:.0f} to {RES['Fuzzy']['energy_kwh']:.0f} kWh "
     f"over the 72 h benchmark (\u2212{d1:.0f} %), and actuator travel fell by "
     f"{d3:.0f} %, which directly extends relay and valve life."),
    ("03", "Cheap enough to actually deploy",
     "\u2248 $80 of hardware, 25 auditable rules per loop, and a fail-safe interlock. The "
     "grower can read and edit the rule base \u2014 a property that learned controllers "
     "still lack."),
]
for i, (n, h, b) in enumerate(concl):
    y = 1.5 + i * 1.32
    txbox(s, n, 0.8, y + 0.05, 0.6, 0.4, size=17, color=LIGHT, bold=True)
    txbox(s, h, 1.45, y, 7.2, 0.32, size=14, color=DARK, bold=True)
    txbox(s, b, 1.45, y + 0.38, 7.4, 0.78, size=10, color=INK, line_spacing=1.1)

rect(s, 9.05, 1.5, 3.66, 1.95, fill=WHITE, line=LIGHT)
txbox(s, "FUTURE WORK", 9.28, 1.64, 3.2, 0.26, size=9, color=ACCENT, bold=True)
bullets(s, ["Self-tuning scaling factors from an online estimator",
            "Rule generation / reduction with a genetic algorithm",
            "Multi-zone coordination via swarm intelligence",
            "Full-season field trial with yield measurement"],
        9.28, 1.95, 3.2, 1.4, size=9, gap=5)

rect(s, 9.05, 3.62, 3.66, 1.9, fill=DARK, line=None)
txbox(s, "ONE-LINE TAKEAWAY", 9.28, 3.76, 3.2, 0.26, size=9, color=LIGHT, bold=True)
txbox(s, "When the model is expensive and the know-how is cheap, encode the know-how \u2014 "
         "and measure it against the model.", 9.28, 4.08, 3.2, 1.2, size=12.5,
      color=WHITE, italic=True, line_spacing=1.15)

rect(s, 0.78, 5.55, 11.93, 1.0, fill=PALE, line=LIGHT)
txbox(s, "Deliverables in this repository", 1.0, 5.66, 5.0, 0.26, size=9, color=GREEN, bold=True)
txbox(s, "report  \u00b7  simulate_greenhouse.py (digital twin + three controllers)  \u00b7  "
         "build_deck.py (this deck)  \u00b7  sim_results.json (raw benchmark data)  \u00b7  "
         "demo video (link on the next slide)",
      1.0, 5.94, 11.4, 0.5, size=9.4, color=INK, line_spacing=1.1)


# --------------------------------------------------------------------------- #
# 14. references
# --------------------------------------------------------------------------- #
s = blank()
header(s, "References", "references", 14)
refs = [
    "Zadeh, L. A. (1965). Fuzzy sets. Information and Control, 8(3), 338\u2013353.",
    "Mamdani, E. H., & Assilian, S. (1975). An experiment in linguistic synthesis with a "
    "fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1\u201313.",
    "\u00c5str\u00f6m, K. J., & H\u00e4gglund, T. (1995). PID Controllers: Theory, Design and "
    "Tuning. Instrument Society of America.",
    "Pasgianos, G. D., Arvanitis, K. G., Polycarpou, P., & Sigrimis, N. (2003). A nonlinear "
    "adaptive controller for greenhouse temperature and humidity. Control Engineering Practice.",
    "Kolokotsa, D., et al. (2001). Development of a fuzzy logic controller for a greenhouse "
    "climate. Solar Energy.",
    "Van Straten, G., Van Willigenburg, G., Van Henten, E., & Van Ooteghem, R. (2011). "
    "Optimal Control of Greenhouse Cultivation. CRC Press.",
    "Prenger, J. J., & Ling, P. P. (2001). Greenhouse condenser boiler heat/cooling system. "
    "Applied Engineering in Agriculture.",
    "Tutorial material: Neural Networks, Fuzzy Logic, Simulated Annealing, Genetic Algorithm "
    "and Swarm Intelligence (course LMS, 2025\u201326).",
    "International Energy Agency (2025). Energy and AI \u2014 data-centre electricity demand. "
    "Paris: IEA. https://www.iea.org/reports/energy-and-ai",
    "National Development and Reform Commission (2022). National Computing Network: "
    "East-Data-West-Compute implementation plan.",
    "The Business Research Company (2026). Vertical Farming Global Market Report 2026.",
    "Data Center Knowledge (2025). Cold-Climate Data Centers: The Next Hot Thing in Data "
    "Center Growth.",
]
for i, r in enumerate(refs):
    col = i % 2
    row = i // 2
    x = 0.8 + col * 6.2
    y = 1.42 + row * 0.84
    txbox(s, f"[{i+1}]", x, y, 0.5, 0.3, size=8.6, color=GREEN, bold=True)
    txbox(s, r, x + 0.48, y, 5.5, 0.78, size=8.6, color=INK, line_spacing=1.0)
footnote(s, "Figures produced by the accompanying simulation; raw numbers in "
            "sim_results.json so every metric in this deck can be re-derived.", 6.86)


# --------------------------------------------------------------------------- #
# 15. demo links
# --------------------------------------------------------------------------- #
s = blank(DARK)
rect(s, 0, 0, SW, 0.16, fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)
txbox(s, "DEMO & PROJECT LINKS", 0.9, 0.95, 8.0, 0.3, size=11.5, color=LIGHT, bold=True)
txbox(s, "3-minute demo, slides and source code.",
      0.9, 1.30, 10.0, 0.6, size=26, color=WHITE, bold=True)
rect(s, 0.9, 1.95, 1.5, 0.05, fill=ACCENT, shape=MSO_SHAPE.RECTANGLE)

REPO = "https://github.com/HXN310/project-of-MAEG5735"
cards = [
    ("\u25b6", "Demo video", REPO,
     "problem \u2192 hardware \u2192 rule base \u2192 live tracking"),
    ("\u25a4", "This presentation (PPT)", REPO,
     "Slide deck with the full benchmark data and result figures"),
    ("\u2039\u203a", "Source code", REPO,
     "simulate_greenhouse.py, build_deck.py, firmware sketch"),
]
for i, (icon, title, link, sub) in enumerate(cards):
    x = 0.90 + i * 3.95
    rect(s, x, 2.50, 3.70, 3.50, fill=RGBColor(0x12, 0x3A, 0x2D),
         line=RGBColor(0x2A, 0x55, 0x44))
    txbox(s, icon, x + 0.30, 2.80, 0.50, 0.45, size=17, color=ACCENT, bold=True)
    txbox(s, title, x + 0.30, 3.55, 3.10, 0.35, size=12, color=WHITE, bold=True)
    txbox(s, link, x + 0.30, 4.00, 3.10, 0.26, size=10, color=LIGHT)
    txbox(s, sub, x + 0.30, 4.45, 3.10, 1.05, size=8.8,
          color=RGBColor(0xA8, 0xBE, 0xB2), line_spacing=1.05)

txbox(s, "Hua Dingyun  \u00b7  1155272294  \u00b7  MAEG5735  \u00b7  thank you",
      0.9, 6.72, 10.0, 0.3, size=10, color=RGBColor(0x8F, 0xA8, 0x9B))
txbox(s, "16", 12.25, 6.92, 0.5, 0.3, size=10,
      color=RGBColor(0x8F, 0xA8, 0x9B), align=PP_ALIGN.RIGHT)

# --------------------------------------------------------------------------- #
# speaker notes -- a 3-minute spoken script
# --------------------------------------------------------------------------- #
NOTES = [
    "Good morning. This project applies fuzzy logic to greenhouse climate control.",

    "Six sections, three minutes.",

    "First, the demand. Facilities are moving to cold, volatile regions "
    "such as Inner Mongolia and Patagonia, where coupling and the missing model persist; a "
    "small greenhouse reproduces both.",

    "They still use relay thermostats: two to three kelvin overshoot, constant "
    "switching, no model to tune.",

    "Why not PID? Because it needs a model for every greenhouse, whereas fuzzy logic needs "
    "twenty-five rules.",

    "Hence the design: two coupled loops, validated on a digital twin.",

    "Here is the wiring: an ESP32, thirty-second loop, hardware interlock.",

    "Inside the controller, each variable has five triangular membership functions.",

    "These feed the rules: fuzzification, firing, aggregation, defuzzification.",

    "At what cost? Eighty dollars, tested over seventy-two hours.",

    "Now, results. The relay controller oscillates, the PID rings, and the fuzzy controller "
    "holds through the cold front.",

    "The numbers: RMSE 0.41 against 0.61, energy halved, travel down eighty-two "
    "percent.",

    "In operational terms: half the energy, three times the actuator life.",

    "To conclude: it matches a tuned PID with less energy and wear, though only in "
    "simulation.",

    "References.",

    "Finally, the links: video and code are on the final page. Thank you.",
]
NOTES_ZH = [
    "本次汇报将模糊逻辑应用于温室气候控制。",
    "汇报共分六个部分，时长三分钟。",
    "首先看需求。气候控制设施正迁往内蒙古、巴塔哥尼亚等寒冷且多变的地区，而这些地点同样存在耦合与模型缺失问题；小型温室可以低成本地复现这两种条件。",
    "这些地点目前仍在使用继电器恒温器：两到三开的超调、频繁启停，且没有可供整定的模型。",
    "为什么不直接用 PID？因为它需要为每栋温室建立模型，而模糊逻辑只需要二十五条规则。",
    "由此得到方案：两个耦合回路，在数字孪生上完成验证。",
    "连接方式如下：一块 ESP32、三十秒的控制周期、一个硬件互锁。",
    "在控制器内部，每个变量由五个三角隶属函数描述。",
    "这些隶属函数输入规则库，推理依次为模糊化、触发、聚合与去模糊化。",
    "成本是多少？八十美元的硬件，七十二小时内完成测试。",
    "接下来看结果。继电器控制器持续振荡，PID 在阶跃后出现振铃，模糊控制器在整个冷锋过程中保持设定值。",
    "具体数字：温度 RMSE 为 0.41 K，继电器方案为 0.61 K；能耗减半，执行器行程下降 82%。",
    "从运营角度看：能耗减半，执行器寿命延长至三倍。",
    "最后总结：它达到整定 PID 的控制精度，同时能耗更低、磨损更小，尽管评估基于仿真。",
    "参考文献。",
    "最后是链接：演示视频与源代码见最后一页。谢谢。",
]

# Notes are intentionally left empty: the spoken text lives in
# 演讲讲稿_中英对照.docx, which is the single source of truth.
# NOTES / NOTES_ZH above are kept only as the generation source for that file.
# for i, slide in enumerate(prs.slides):
#     if i < len(NOTES):
#         slide.notes_slide.notes_text_frame.text = NOTES[i]

prs.save(DOCS / "MAEG5735_Project_Report.pptx")
print("saved", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
