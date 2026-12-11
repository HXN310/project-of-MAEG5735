# Fuzzy Logic Adaptive Climate Control for an Automated Greenhouse

MAEG5735 — Term Project · Hua Dingyun (1155272294)

A model-free Mamdani fuzzy controller for greenhouse temperature and humidity,
benchmarked against a conventional ON/OFF thermostat and a tuned PID controller
on an identical 72-hour weather trace.

---

## The problem

Small greenhouses still run on relay thermostats. They overshoot by 2–3 K,
switch actuators 10–20 times an hour, and — because temperature and humidity are
strongly coupled — the two loops fight each other. A PID controller would fix
much of this, but it needs a tuned model per house, per crop and per season,
which most growers cannot fund.

## The approach

Replace the model with twenty-five interpretable rules per loop.

- **Two coupled loops.** A temperature loop drives the heater and ventilation;
  a humidity loop drives the humidifier and dehumidifier. A hardware interlock
  prevents heating and ventilation from running together.
- **Incremental temperature control** removes steady-state error, while the
  humidity loop is positional so that zero error commands zero humidification.
- **Validation before hardware.** A physics-based digital twin replays 72 hours
  of weather — including cloud cover and a 5 K cold front — and benchmarks all
  three controllers on the same disturbance sequence.

## Results

72-hour benchmark, warm-up of the first 18 h discarded.

| Controller | RMSE (K) | MAE (K) | Max dev (K) | RH RMSE (%) | Energy (kWh) | Actuator travel/day |
|---|---|---|---|---|---|---|
| ON/OFF (baseline) | 0.608 | 0.442 | 3.054 | 1.16 | 374.7 | 641 |
| PID (reference)   | 0.421 | 0.213 | 2.560 | 0.79 | 201.1 | 158 |
| **Fuzzy (this work)** | **0.413** | **0.163** | **2.680** | **0.62** | **190.8** | **114** |

Relative to the installed ON/OFF thermostat:

- **−49 %** electrical energy
- **−32 %** temperature RMSE
- **−82 %** actuator travel

The fuzzy controller matches a tuned PID on tracking error while using less
energy and causing less actuator wear — with no plant model and no gain schedule.

![Temperature tracking](figures/fig1_tracking.png)

## Repository layout

```
.
├── simulate_greenhouse.py     plant model + three controllers → data/
├── build_deck.py              generates docs/MAEG5735_Project_Report.pptx
├── make_demo_html.py          generates web/greenhouse_demo.html
├── make_script.py             generates the bilingual speaker script
├── qa_check.py                deliverable self-check (slide count, numbers, files)
├── crosscheck.py              Python vs MATLAB constant/rule/gain comparison
├── greenhouse_fuzzy.m         MATLAB port (runs standalone, produces 4 figures)
├── greenhouse_fuzzy_live.mlx  MATLAB live script version
├── run_simulation.bat         one-click simulation (Windows)
├── run_demo.bat               opens the interactive live demo
├── run_auto_demo.bat          opens the self-running demo (for recording)
├── rebuild_pptx.bat           rebuilds the deck
├── data/
│   ├── sim_results.json       all numbers used in the report
│   └── disturbance.csv        sensor-noise sequence shared by Python and MATLAB
├── figures/                   four result figures exported from MATLAB
├── docs/
│   ├── MAEG5735_Project_Report.pptx
│   ├── Presentation_Script_CN_EN.docx
│   ├── Presentation_Script_CN_EN.md
│   └── Video_Production_Guide_zh.md
└── web/
    ├── greenhouse_demo.html   static charts (offline, no server)
    ├── live_demo.html         interactive replay: play / pause / scrub
    └── auto_demo.html         self-running version with captions
```

## Quick start

Requirements: Python 3.10+, NumPy. No other dependencies.

```bash
python simulate_greenhouse.py      # writes data/sim_results.json and data/disturbance.csv
python make_demo_html.py           # writes web/greenhouse_demo.html
python build_deck.py               # writes docs/MAEG5735_Project_Report.pptx
```

On Windows you can double-click `run_simulation.bat` instead.

Then open `web/greenhouse_demo.html` in any browser — the charts are hand-written
SVG, so the page works offline with no install.

## MATLAB version

Open `greenhouse_fuzzy.m` in MATLAB and press **F5**. It prints the same metric
table and produces four figures:

1. 72-hour temperature tracking
2. Electrical energy breakdown
3. Membership functions
4. Rule table and interpolated control surface

The MATLAB port reads `data/disturbance.csv`, so its numbers match the Python run
exactly. **Do not delete that file** — without it MATLAB falls back to its own RNG
and the results drift by about ±0.02.

## Verification

```bash
python crosscheck.py    # compares constants, rule base, gains, results
python qa_check.py      # checks slides, page numbers, numbers, files
```

Both should report zero problems. Current status: **crosscheck 0 problems,
qa_check 0 failures**.

## Design notes

- 30 s control step, 15 min logging interval, 72 h horizon.
- Plant: 100 m² glasshouse, thermal capacitance 1.1 MJ/K, envelope UA 320 W/K,
  12 air changes per hour at full ventilation, 9 kW heater, 5.2 kW fan-pad.
- Fuzzy sets: five triangular terms per variable (NB, NS, Z, PS, PB), 50 % overlap.
- Rule base: symmetric 5×5 table, twenty-five consequents shared by both loops.
- Sensor noise σ = 0.12 K / 0.6 % RH, actuator lag τ = 90 s — both applied
  identically to all three controllers.

## Licence

MIT — see [LICENSE](LICENSE).
