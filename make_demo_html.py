"""Build a self-contained HTML demo page from sim_results.json.

No third-party plotting library: every chart is hand-written SVG, so the page
opens in any browser with no server, no internet and no extra install.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import json
import math

D = json.load(open(DATA / "sim_results.json", encoding="utf-8"))
RES = D["results"]
TR = D["traces"]
RULE = D["rule_table"]

DARK, GREEN, MID, LIGHT, PALE = "#0B2F24", "#2D6A4F", "#529B7A", "#B7E4CD", "#EDF6F1"
ACCENT, AMBER, BLUE, GREY = "#E76F51", "#F4A261", "#3E6DA8", "#8FA89B"
INK = "#1B2B25"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --------------------------------------------------------------------------- #
# 1. temperature tracking chart
# --------------------------------------------------------------------------- #
W, H = 1120, 420
PL, PR, PT, PB = 62, 24, 22, 46
T_MIN, T_MAX = 5.0, 30.0


def sx(t):
    return PL + (t / 72.0) * (W - PL - PR)


def sy(v):
    return PT + (T_MAX - v) / (T_MAX - T_MIN) * (H - PT - PB)


def path_for(pts, dash=None, color=GREEN, width=2.0, opacity=1.0):
    d = " ".join(f"{sx(p['t_h']):.1f},{sy(p['T_in']):.1f}" for p in pts)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round" '
            f'stroke-linecap="round" opacity="{opacity}"{dash_attr}/>')


def series(pts, key, dash=None, color=GREEN, width=2.0, opacity=1.0):
    d = " ".join(f"{sx(p['t_h']):.1f},{sy(p[key]):.1f}" for p in pts)
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<polyline points="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round" '
            f'stroke-linecap="round" opacity="{opacity}"{dash_attr}/>')


base = TR["Fuzzy"]
pts_off = TR["On-Off"][::2]
pts_pid = TR["PID"][::2]
pts_fz = TR["Fuzzy"][::2]
pts_sp = TR["Fuzzy"][::2]

grid = []
for v in range(5, 31, 5):
    y = sy(v)
    grid.append(f'<line x1="{PL}" y1="{y:.1f}" x2="{W-PR}" y2="{y:.1f}" '
                f'stroke="#DCE8E1" stroke-width="1"/>')
    grid.append(f'<text x="{PL-10}" y="{y+4:.1f}" text-anchor="end" '
                f'font-size="11" fill="{GREY}">{v}</text>')
for h in range(0, 73, 6):
    x = sx(h)
    grid.append(f'<line x1="{x:.1f}" y1="{PT}" x2="{x:.1f}" y2="{H-PB}" '
                f'stroke="#EEF4F0" stroke-width="1"/>')
    grid.append(f'<text x="{x:.1f}" y="{H-PB+18}" text-anchor="middle" '
                f'font-size="11" fill="{GREY}">{h}</text>')

track = "".join(grid)
track += series(pts_sp, "T_out", "2,5", "#A9B8B0", 1.4, 0.9)
track += series(pts_sp, "T_sp", "9,6", "#0B2F24", 1.6, 0.85)
track += path_for(pts_off, color=ACCENT, width=2.0)
track += path_for(pts_pid, color=BLUE, width=2.0)
track += path_for(pts_fz, color=GREEN, width=2.4)
track += (f'<text x="{(PL+W-PR)/2:.0f}" y="{H-8}" text-anchor="middle" '
          f'font-size="12" fill="{INK}">Elapsed time (h)</text>')
track += (f'<text x="16" y="{(PT+H-PB)/2:.0f}" text-anchor="middle" font-size="12" '
          f'fill="{INK}" transform="rotate(-90 16 {(PT+H-PB)/2:.0f})">Temperature (°C)</text>')

legend = [("ON/OFF", ACCENT, ""), ("PID", BLUE, ""), ("Fuzzy", GREEN, ""),
          ("Set-point", DARK, "9,6"), ("Outdoor", "#A9B8B0", "2,5")]
lgl = []
lx = PL
for name, col, dash in legend:
    d = f' stroke-dasharray="{dash}"' if dash else ""
    lgl.append(f'<line x1="{lx}" y1="8" x2="{lx+26}" y2="8" stroke="{col}" '
               f'stroke-width="2.4"{d}/>')
    lgl.append(f'<text x="{lx+32}" y="12" font-size="11.5" fill="{INK}">{name}</text>')
    lx += 120
track = "".join(lgl) + track

# --------------------------------------------------------------------------- #
# 2. energy stacked bars
# --------------------------------------------------------------------------- #
EW, EH = 560, 320
EPL, EPR, EPT, EPB = 52, 16, 20, 46
EMAX = 400.0


def ey(v):
    return EPT + (EMAX - v) / EMAX * (EH - EPT - EPB)


keys = [("heat", "Heating", ACCENT), ("fan", "Ventilation", GREEN),
        ("hum", "Humidification", MID), ("dehum", "Dehumidification", AMBER)]
names = ["On-Off", "PID", "Fuzzy"]
bw, gap = 86, 62
bars = []
for i, nm in enumerate(names):
    x0 = EPL + 40 + i * (bw + gap)
    bottom = ey(0)
    for key, label, col in keys:
        val = RES[nm]["energy_breakdown_kwh"][key]
        top = ey(RES[nm]["energy_breakdown_kwh"].get("_acc", 0) + val)
        acc = 0.0
        for k2, _, _ in keys:
            if k2 == key:
                break
            acc += RES[nm]["energy_breakdown_kwh"][k2]
        top = ey(acc + val)
        hgt = bottom - top
        if hgt > 0.4:
            bars.append(f'<rect x="{x0}" y="{top:.1f}" width="{bw}" height="{hgt:.1f}" '
                        f'fill="{col}"/>')
        bottom = top
    bars.append(f'<text x="{x0+bw/2}" y="{EH-EPB+18}" text-anchor="middle" '
                f'font-size="12" fill="{INK}">{nm}</text>')
    total = RES[nm]["energy_kwh"]
    bars.append(f'<text x="{x0+bw/2}" y="{top-7:.1f}" text-anchor="middle" '
                f'font-size="11" font-weight="bold" fill="{DARK}">{total:.0f}</text>')

egrid = []
for v in range(0, 401, 100):
    y = ey(v)
    egrid.append(f'<line x1="{EPL}" y1="{y:.1f}" x2="{EW-EPR}" y2="{y:.1f}" '
                 f'stroke="#DCE8E1" stroke-width="1"/>')
    egrid.append(f'<text x="{EPL-8}" y="{y+4:.1f}" text-anchor="end" '
                 f'font-size="11" fill="{GREY}">{v}</text>')
egrid.append(f'<text x="{(EPL+EW-EPR)/2:.0f}" y="{EH-6}" text-anchor="middle" '
             f'font-size="11.5" fill="{INK}">72 h electrical energy (kWh)</text>')
energy = "".join(egrid) + "".join(bars)
eleg = []
lx = EPL + 40
for key, label, col in keys:
    eleg.append(f'<rect x="{lx}" y="{EH-EPB+30}" width="10" height="10" fill="{col}" rx="2"/>')
    eleg.append(f'<text x="{lx+15}" y="{EH-EPB+39}" font-size="10" fill="{INK}">{label}</text>')
    lx += 118
energy += "".join(eleg)

# --------------------------------------------------------------------------- #
# 3. membership functions
# --------------------------------------------------------------------------- #
MW, MH = 520, 260
MPL, MPR, MPT, MPB = 48, 16, 16, 40


def tri(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    return (x - a) / (b - a) if x < b else (c - x) / (c - b)


def mx(x):
    return MPL + (x + 1.0) / 2.0 * (MW - MPL - MPR)


def my(v):
    return MPT + (1.0 - v) * (MH - MPT - MPB)


terms = [("NB", -1.0, DARK), ("NS", -0.5, MID), ("Z", 0.0, GREEN),
         ("PS", 0.5, AMBER), ("PB", 1.0, ACCENT)]
mem = []
for nm, c, col in terms:
    pts = []
    for i in range(41):
        x = -1.0 + i * 0.05
        v = tri(x, c - 0.5, c, c + 0.5)
        pts.append(f"{mx(x):.1f},{my(v):.1f}")
    mem.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" '
               f'stroke-width="2.2" stroke-linejoin="round"/>')
    mem.append(f'<text x="{mx(c):.1f}" y="{MPT+12}" text-anchor="middle" '
               f'font-size="10.5" font-weight="bold" fill="{col}">{nm}</text>')

mgrid = []
for v in [0, 0.25, 0.5, 0.75, 1.0]:
    y = my(v)
    mgrid.append(f'<line x1="{MPL}" y1="{y:.1f}" x2="{MW-MPR}" y2="{y:.1f}" '
                 f'stroke="#EEF4F0" stroke-width="1"/>')
    mgrid.append(f'<text x="{MPL-8}" y="{y+4:.1f}" text-anchor="end" '
                 f'font-size="10.5" fill="{GREY}">{v:g}</text>')
for xv in [-1.0, -0.5, 0.0, 0.5, 1.0]:
    mgrid.append(f'<text x="{mx(xv):.1f}" y="{MH-MPB+18}" text-anchor="middle" '
                 f'font-size="10.5" fill="{GREY}">{xv:g}</text>')
mgrid.append(f'<line x1="{MPL}" y1="{my(0):.1f}" x2="{MW-MPR}" y2="{my(0):.1f}" '
             f'stroke="#B9CCC2" stroke-width="1.4"/>')
membership = "".join(mgrid) + "".join(mem)

# --------------------------------------------------------------------------- #
# 4. rule table + surface
# --------------------------------------------------------------------------- #
def cell_color(v):
    if v <= -0.75:
        return "#C0392B", "#FFFFFF"
    if v <= -0.25:
        return "#E08A6F", "#FFFFFF"
    if v < 0.25:
        return "#F2E9DF", INK
    if v < 0.75:
        return "#9ED0B4", INK
    return "#2D6A4F", "#FFFFFF"


rule_rows = []
for i, nm in enumerate(["NB", "NS", "Z", "PS", "PB"]):
    cells = [f'<th class="rh">{nm}</th>']
    for j, v in enumerate(RULE[i]):
        bg, fg = cell_color(float(v))
        txt = "0.0" if abs(float(v)) < 1e-9 else f"{float(v):+.1f}"
        cells.append(f'<td style="background:{bg};color:{fg}">{txt}</td>')
    rule_rows.append("<tr>" + "".join(cells) + "</tr>")
rule_table = (
    '<table class="rules"><thead><tr><th></th>'
    + "".join(f"<th>{c}</th>" for c in ["NB", "NS", "Z", "PS", "PB"])
    + "</tr></thead><tbody>" + "".join(rule_rows) + "</tbody></table>"
)

# 11x11 surface
SURF = D["fuzzy_surface"]
sw = 300
cellw = sw / 11.0
surf = [f'<svg viewBox="0 0 {sw+40} {sw+40}" width="100%" role="img">']
for i in range(11):
    for j in range(11):
        v = SURF[i][j]
        bg, _ = cell_color(float(v))
        surf.append(f'<rect x="{j*cellw+34:.1f}" y="{i*cellw+6:.1f}" '
                    f'width="{cellw-1.5:.1f}" height="{cellw-1.5:.1f}" fill="{bg}" rx="2"/>')
surf.append(f'<text x="{34+sw/2}" y="{sw+30}" text-anchor="middle" font-size="10" '
            f'fill="{GREY}">error-rate →</text>')
surf.append(f'<text x="14" y="{6+sw/2}" text-anchor="middle" font-size="10" fill="{GREY}" '
            f'transform="rotate(-90 14 {6+sw/2})">error →</text>')
surf.append("</svg>")
surface = "".join(surf)

# --------------------------------------------------------------------------- #
# 5. page
# --------------------------------------------------------------------------- #
m = {n: RES[n] for n in names}
d_energy = (m["On-Off"]["energy_kwh"] - m["Fuzzy"]["energy_kwh"]) / m["On-Off"]["energy_kwh"] * 100
d_rmse = (m["On-Off"]["temp_rmse"] - m["Fuzzy"]["temp_rmse"]) / m["On-Off"]["temp_rmse"] * 100
d_travel = (m["On-Off"]["actuator_travel"] - m["Fuzzy"]["actuator_travel"]) / m["On-Off"]["actuator_travel"] * 100

rows = []
for nm, cls in [("On-Off", ""), ("PID", ""), ("Fuzzy", "best")]:
    r = RES[nm]
    rows.append(
        f'<tr class="{cls}"><td class="name">{nm}</td>'
        f'<td>{r["temp_rmse"]:.3f}</td><td>{r["temp_mae"]:.3f}</td>'
        f'<td>{r["temp_max_dev"]:.2f}</td><td>{r["rh_rmse_pct"]:.2f}</td>'
        f'<td>{r["energy_kwh"]:.1f}</td><td>{r["actuator_travel"]:.0f}</td></tr>')

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fuzzy Greenhouse Controller — Live Benchmark</title>
<style>
  :root {{
    --dark:{DARK}; --green:{GREEN}; --mid:{MID}; --light:{LIGHT}; --pale:{PALE};
    --accent:{ACCENT}; --amber:{AMBER}; --ink:{INK};
  }}
  * {{ box-sizing:border-box; }}
  body {{
    margin:0; background:#F1F6F3; color:var(--ink);
    font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
  }}
  .wrap {{ max-width:1180px; margin:0 auto; padding:0 28px 60px; }}
  header {{
    background:var(--dark); color:#fff; padding:46px 0 38px; margin-bottom:34px;
    border-top:6px solid var(--accent);
  }}
  header .wrap {{ padding-bottom:0; }}
  header .kicker {{ color:var(--light); font-size:11.5px; letter-spacing:.14em;
    font-weight:700; margin-bottom:14px; }}
  header h1 {{ margin:0 0 12px; font-size:40px; line-height:1.15; font-weight:700; }}
  header p {{ margin:0; color:#C8D8CF; font-size:15px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin-bottom:34px; }}
  .kpi {{ background:#fff; border:1px solid var(--light); border-radius:10px;
    padding:18px 20px 20px; position:relative; overflow:hidden; }}
  .kpi::before {{ content:""; position:absolute; left:0; top:0; width:100%; height:4px;
    background:var(--green); }}
  .kpi.a::before {{ background:var(--accent); }}
  .kpi.b::before {{ background:var(--amber); }}
  .kpi .v {{ font-size:34px; font-weight:700; color:var(--green); line-height:1; }}
  .kpi.a .v {{ color:var(--accent); }}
  .kpi .l {{ font-size:11.5px; color:#5E6F66; margin-top:9px; line-height:1.35; }}
  .card {{ background:#fff; border:1px solid var(--light); border-radius:10px;
    padding:22px 26px 26px; margin-bottom:26px; }}
  .card h2 {{ margin:0 0 4px; font-size:19px; color:var(--dark); }}
  .card .sub {{ font-size:12.5px; color:#63736A; margin:0 0 16px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13.5px; }}
  thead th {{ background:var(--dark); color:#fff; padding:11px 10px;
    font-size:12.5px; text-align:center; font-weight:700; }}
  thead th:first-child {{ text-align:left; }}
  tbody td {{ padding:10px; text-align:center; border-bottom:1px solid #E6EFE9; }}
  tbody td.name {{ text-align:left; font-weight:700; color:var(--dark); }}
  tr.best td {{ background:#E4F2E9; font-weight:700; }}
  .two {{ display:grid; grid-template-columns:1.05fr .95fr; gap:24px; }}
  .rules th {{ background:var(--dark); color:#fff; font-size:12px; padding:8px; }}
  .rules th.rh {{ background:#fff; color:#5E6F66; }}
  .rules td {{ width:19%; height:52px; text-align:center; font-size:13px;
    font-weight:700; border:2px solid #fff; border-radius:3px; }}
  .rules tbody td:first-child {{ border:none; }}
  .foot {{ color:#63736A; font-size:12px; margin-top:6px; line-height:1.6; }}
  .tag {{ display:inline-block; background:var(--pale); color:var(--green);
    font-size:11px; font-weight:700; padding:4px 9px; border-radius:5px;
    margin-right:6px; }}
  .cols {{ display:grid; grid-template-columns:1fr 1fr; gap:24px; }}
  @media (max-width:900px) {{
    .kpis, .two, .cols {{ grid-template-columns:1fr; }}
    header h1 {{ font-size:28px; }}
  }}
</style>
</head>
<body>
<header><div class="wrap">
  <div class="kicker">FUZZY LOGIC · AUTOMATED GREENHOUSE · 72-HOUR DIGITAL-TWIN BENCHMARK</div>
  <h1>Fuzzy Logic Adaptive Climate Control<br>for an Automated Greenhouse</h1>
  <p>Model-free Mamdani controller, benchmarked against a relay thermostat and a tuned PID on one shared weather trace.</p>
</div></header>

<div class="wrap">

  <div class="kpis">
    <div class="kpi a"><div class="v">−{d_energy:.0f}%</div>
      <div class="l">electrical energy versus the installed ON/OFF thermostat</div></div>
    <div class="kpi a"><div class="v">−{d_rmse:.0f}%</div>
      <div class="l">temperature RMSE versus the installed thermostat</div></div>
    <div class="kpi b"><div class="v">−{d_travel:.0f}%</div>
      <div class="l">actuator travel, a proxy for relay and valve wear</div></div>
    <div class="kpi"><div class="v">{RES['Fuzzy']['temp_rmse']:.2f} K</div>
      <div class="l">residual temperature RMSE of the fuzzy controller</div></div>
  </div>

  <div class="card">
    <h2>Temperature tracking — 72 hours</h2>
    <p class="sub">Identical weather, identical sensor noise (σ = 0.12 K), identical 5 K cold front at hour 40.</p>
    <svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Temperature tracking chart">{track}</svg>
  </div>

  <div class="two">
    <div class="card">
      <h2>Performance summary</h2>
      <p class="sub">18 h warm-up discarded · travel is actuator-command change per day.</p>
      <table>
        <thead><tr><th>Controller</th><th>RMSE (K)</th><th>MAE (K)</th><th>Max dev (K)</th>
        <th>RH RMSE (%)</th><th>Energy (kWh)</th><th>Travel/day</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
      <p class="foot"><span class="tag">READ</span> Fuzzy matches a tuned PID on error while using
      less energy and far fewer actuator movements; against the installed relay thermostat it is a
      different class of controller.</p>
    </div>
    <div class="card">
      <h2>Where the energy goes</h2>
      <p class="sub">Stacked by actuator over the same 72-hour run.</p>
      <svg viewBox="0 0 {EW} {EH}" width="100%" role="img" aria-label="Energy breakdown">{energy}</svg>
    </div>
  </div>

  <div class="two">
    <div class="card">
      <h2>Rule base — 5 × 5 linguistic rules</h2>
      <p class="sub">Rows: temperature/humidity error. Columns: error rate. Cell = consequent Δu.</p>
      {rule_table}
      <p class="foot">Red = heat up, cream = hold, green = cool down / dehumidify.</p>
    </div>
    <div class="card">
      <h2>Membership functions</h2>
      <p class="sub">Five triangular terms on the normalised universe, 50 % overlap.</p>
      <svg viewBox="0 0 {MW} {MH}" width="100%" role="img" aria-label="Membership functions">{membership}</svg>
      <h2 style="margin-top:18px">Interpolated control surface</h2>
      <p class="sub">Weighted centroid output over the full 11 × 11 input grid.</p>
      {surface}
    </div>
  </div>

  <div class="card">
    <h2>How to reproduce</h2>
    <p class="sub">Everything on this page is generated from <code>sim_results.json</code>.</p>
    <p class="foot">
      <code>simulate_greenhouse.py</code> — plant model + three controllers → writes the JSON.<br>
      <code>make_demo_html.py</code> — this page.<br>
      <code>build_deck.py</code> — the PowerPoint report.
    </p>
  </div>
</div>
</body>
</html>
"""

with open(WEB / "greenhouse_demo.html", "w", encoding="utf-8") as f:
    f.write(html)
print("wrote greenhouse_demo.html", len(html), "bytes")
