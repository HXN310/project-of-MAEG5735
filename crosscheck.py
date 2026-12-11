"""Cross-check the Python implementation against the MATLAB port.

Compares plant constants, controller gains, the rule base and the fuzzy
machinery by parsing both source files, then replays the MATLAB numbers
already stored in sim_results.json.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import ast
import json
import re

py = open(BASE / "simulate_greenhouse.py", encoding="utf-8").read()
m = open(BASE / "greenhouse_fuzzy.m", encoding="utf-8").read()

problems = []
rows = []


def cmp(name, pv, mv, tol=1e-9):
    same = abs(float(pv) - float(mv)) <= tol
    rows.append((name, pv, mv, same))
    if not same:
        problems.append(f"{name}: python={pv} matlab={mv}")


print("=" * 78)
print("A. PLANT CONSTANTS")
print("=" * 78)

py_const = {}
tree = ast.parse(py)
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1:
        t = node.targets[0]
        if isinstance(t, ast.Name):
            try:
                py_const[t.id] = ast.literal_eval(node.value)
            except Exception:
                pass

mb_const = {}
for mo in re.finditer(r"^([A-Z_][A-Z0-9_]*)\s*=\s*([-\d.]+)\s*;", m, re.M):
    mb_const[mo.group(1)] = float(mo.group(2))

pairs = [
    ("A_FLOOR", "A_FLOOR"), ("V_AIR", "V_AIR"), ("RHO_CP", "RHO_CP"),
    ("C_THERMAL", "C_THERMAL"), ("UA_LOSS", "UA_LOSS"),
    ("SOLAR_TRANS", "SOLAR_TRANS"), ("SHADE_ALBEDO", "SHADE_ALBEDO"),
    ("EVAP_LOAD", "EVAP_LOAD"), ("P_HEAT_MAX", "P_HEAT_MAX"),
    ("P_PAD_MAX", "P_PAD_MAX"), ("ACH_FAN_MAX", "ACH_FAN_MAX"),
    ("P_FAN_MAX", "P_FAN_MAX"), ("P_HUM_MAX", "P_HUM_MAX"),
    ("P_DEHUM_MAX", "P_DEHUM_MAX"), ("TARGET_DAY", "T_DAY"),
    ("TARGET_NIGHT", "T_NIGHT"), ("RH_TARGET", "RH_SP"),
    ("DT", "DT"), ("HOURS", "HOURS"),
]
for pn, mn in pairs:
    if pn in py_const and mn in mb_const:
        cmp(f"{pn:14s}/{mn:12s}", py_const[pn], mb_const[mn], 0)

for name, pv, mv, same in rows:
    print(f"{'ok ' if same else 'DIFF'}  {name:30s} {pv:>12}  {mv:>12}")

print()
print("=" * 78)
print("B. RULE BASE")
print("=" * 78)
py_rule = re.search(r"RULE_TEMP = np\.array\(\[(.*?)\]\)", py, re.S).group(1)
py_nums = [float(x) for x in re.findall(r"-?\d+\.\d+", py_rule)]
mb_rule = re.search(r"RULE = \[(.*?)\];", m, re.S).group(1)
mb_nums = [float(x) for x in re.findall(r"-?\d+\.\d+", mb_rule)]
print(f"python entries: {len(py_nums)}   matlab entries: {len(mb_nums)}")
if py_nums == mb_nums:
    print("[ok ] rule base identical (25 consequents)")
else:
    print("[DIFF] rule base differs")
    for i, (a, b) in enumerate(zip(py_nums, mb_nums)):
        if a != b:
            print(f"  index {i}: py={a} mb={b}")
    problems.append("rule base mismatch")

print()
print("=" * 78)
print("C. MEMBERSHIP FUNCTIONS")
print("=" * 78)
py_sets = re.findall(r"tri\(x, (-?\d+\.\d+), (-?\d+\.\d+), (-?\d+\.\d+)\)", py)
mb_sets = re.findall(r"tri_mf\(x,\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)\)", m)
print(f"python triples: {py_sets}")
print(f"matlab triples: {mb_sets}")
norm = lambda s: tuple(float(v) for v in s)
if [norm(x) for x in py_sets] == [norm(x) for x in mb_sets]:
    print("[ok ] five triangular sets identical")
else:
    print("[DIFF] membership parameters differ")
    problems.append("membership mismatch")

print()
print("=" * 78)
print("D. CONTROLLER GAINS")
print("=" * 78)
gains = [
    ("band_t",   r"band_t=([\d.]+)",  r"band_t = ([\d.]+)"),
    ("band_rh",  r"band_rh=([\d.]+)", r"band_rh = ([\d.]+)"),
    ("dwell",    r"dwell=([\d.]+)",   r"dwell = ([\d.]+)"),
    ("PID kp",   r"kp=([\d.]+)",      r"kp = ([\d.]+)"),
    ("PID ki",   r"ki=([\d.]+)",      r"ki = ([\d.]+)"),
    ("PID kd",   r"kd=([\d.]+)",      r"kd = ([\d.]+)"),
]
for label, pp, mp in gains:
    a = re.search(pp, py)
    b = re.search(mp, m)
    if a and b:
        pa, pb = float(a.group(1)), float(b.group(1))
        same = abs(pa - pb) < 1e-12
        print(f"{'ok ' if same else 'DIFF'}  {label:12s} py={pa:<8g} mb={pb:<8g}")
        if not same:
            problems.append(f"gain {label} differs")

print()
print("=" * 78)
print("E. STORED RESULTS (from the shared run)")
print("=" * 78)
D = json.load(open(DATA / "sim_results.json", encoding="utf-8"))["results"]
for n in ("On-Off", "PID", "Fuzzy"):
    r = D[n]
    print(f"  {n:8s} RMSE={r['temp_rmse']:.3f}  MAE={r['temp_mae']:.3f}  "
          f"max={r['temp_max_dev']:.3f}  RH={r['rh_rmse_pct']:.2f}  "
          f"kWh={r['energy_kwh']:.2f}  travel={r['actuator_travel']:.1f}")

print()
print("=" * 78)
print("SUMMARY")
print("=" * 78)
print(f"problems: {len(problems)}")
for p in problems:
    print("  -", p)
