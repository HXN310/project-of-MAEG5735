"""
Fuzzy Greenhouse Climate Control -- digital-twin simulation
Compares three controllers on an identical 72 h weather trace:
  (1) ON/OFF  (classic threshold / bang-bang)
  (2) PID     (gain-scheduled linear reference controller)
  (3) FUZZY   (Mamdani FIS, 2 x 25 rules, gravity-centroid defuzzification)

Outputs: sim_results.json  (numbers + sampled curves for the deck)
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"
WEB = BASE / "web"
FIG = BASE / "figures"

import json
import math
import numpy as np

# ----------------------------------------------------------------------------
# Plant (greenhouse) parameters -- 100 m2 single-span glasshouse
# ----------------------------------------------------------------------------
A_FLOOR = 100.0          # m2
V_AIR = 300.0            # m3
RHO_CP = 1.2 * 1005.0    # J/(m3 K)
C_THERMAL = 1.1e6        # J/K effective thermal capacitance (air + structure)
UA_LOSS = 320.0          # W/K envelope conduction

SOLAR_TRANS = 0.62       # glass transmissivity
SHADE_ALBEDO = 0.20      # effective fraction of incident solar retained as heat
EVAP_LOAD = 0.45         # fraction of solar gain consumed by crop transpiration

P_HEAT_MAX = 9000.0     # W  heater
P_PAD_MAX = 5200.0       # W  fan-pad evaporative cooling (coupled to vent fan)
ACH_FAN_MAX = 12.0       # air changes per hour at full ventilation
P_FAN_MAX = 900.0        # W  electrical, ventilation fan
P_HUM_MAX = 900.0        # W equivalent, steam humidifier
P_DEHUM_MAX = 1200.0     # W equivalent, dehumidifier

TARGET_DAY, TARGET_NIGHT = 24.0, 21.5
RH_TARGET = 0.65

DT = 30.0                # s
HOURS = 72.0
N = int(HOURS * 3600 / DT)


def outdoor(t_h):
    """Diurnal boundary condition with cloud cover and a cold-front event."""
    temp = 14.0 + 9.0 * math.sin(2 * math.pi * (t_h - 9.0) / 24.0)
    # cold front: 5 K drop between 40 h and 47 h
    if 40.0 <= t_h < 47.0:
        temp -= 5.0 * math.sin(math.pi * (t_h - 40.0) / 7.0)
    solar = max(0.0, 760.0 * math.sin(math.pi * (t_h % 24.0 - 6.0) / 12.0))
    # passing cloud field (deterministic, identical for all controllers)
    cloud = 0.62 + 0.38 * math.sin(2 * math.pi * t_h / 6.7 + 1.1) \
        * math.sin(2 * math.pi * t_h / 11.3)
    solar *= max(0.25, min(1.0, cloud))
    rh_out = 0.72 - 0.22 * math.sin(2 * math.pi * (t_h - 13.0) / 24.0)
    return temp, solar, rh_out


def setpoint(t_h):
    h = t_h % 24.0
    if 7.0 <= h < 21.0:
        return TARGET_DAY, RH_TARGET
    return TARGET_NIGHT, RH_TARGET


# ----------------------------------------------------------------------------
# Mamdani fuzzy inference system (5 linguistic terms, triangular sets)
# ----------------------------------------------------------------------------
TERMS = ["NB", "NS", "Z", "PS", "PB"]


def tri(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    return (x - a) / (b - a) if x < b else (c - x) / (c - b)


def membership(x):
    """5 triangular sets spanning [-1, 1]; outer terms are half-triangles."""
    return np.array([
        tri(x, -2.0, -1.0, -0.5),
        tri(x, -1.0, -0.5, 0.0),
        tri(x, -0.5, 0.0, 0.5),
        tri(x, 0.0, 0.5, 1.0),
        tri(x, 0.5, 1.0, 2.0),
    ])


# incremental rule base: rows = error term, cols = error-rate term
RULE_TEMP = np.array([
    [-1.0, -1.0, -1.0, -0.5,  0.0],
    [-1.0, -1.0, -0.5,  0.0,  0.5],
    [-1.0, -0.5,  0.0,  0.5,  1.0],
    [-0.5,  0.0,  0.5,  1.0,  1.0],
    [ 0.0,  0.5,  1.0,  1.0,  1.0],
])


def fuzzy_increment(e_n, de_n, rule=RULE_TEMP):
    """Weighted average of singleton consequents = centroid of the clipped
    aggregated output set on a symmetric term partition."""
    w = np.outer(membership(e_n), membership(de_n)).ravel()
    if w.sum() < 1e-9:
        return 0.0
    return float(np.dot(w, rule.ravel()) / w.sum())


# ----------------------------------------------------------------------------
# Controllers -> normalised actuator commands (heat, vent, humid, dehumid)
# ----------------------------------------------------------------------------
class OnOff:
    name = "On-Off"

    def __init__(self, band_t=0.3, band_rh=0.025, dwell=30.0):
        self.bt, self.brh = band_t, band_rh
        self.dwell = dwell
        self.hold = 0.0
        self.state = (0.0, 0.0, 0.0, 0.0)

    def __call__(self, e_t, e_rh, dt):
        self.hold += dt
        want = (1.0 if e_t > self.bt else (-1.0 if e_t < -self.bt else self.state[0]),
                1.0 if e_t < -self.bt else (-1.0 if e_t > self.bt else self.state[1]),
                1.0 if e_rh > self.brh else (-1.0 if e_rh < -self.brh else self.state[2]),
                1.0 if e_rh < -self.brh else (-1.0 if e_rh > self.brh else self.state[3]))
        # relay protection: ignore commands that would reverse inside the dwell time
        if self.hold >= self.dwell or abs(e_t) > 4 * self.bt or abs(e_rh) > 4 * self.brh:
            self.hold = 0.0
            self.state = want
        return tuple(max(0.0, v) for v in self.state)


class PID:
    name = "PID"

    def __init__(self, kp=0.50, ki=0.015, kd=0.8):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.i_t = self.h_t = 0.0
        self.i_rh = self.h_rh = 0.0

    def __call__(self, e_t, e_rh, dt):
        d_t = (e_t - self.h_t) / dt
        self.h_t = e_t
        self.i_t = max(-25.0, min(25.0, self.i_t + e_t * dt))
        u_t = self.kp * e_t + self.ki * self.i_t + self.kd * d_t
        heat = max(0.0, min(1.0, u_t))
        vent = max(0.0, min(1.0, -u_t))
        d_rh = (e_rh - self.h_rh) / dt
        self.h_rh = e_rh
        self.i_rh = max(-0.8, min(0.8, self.i_rh + e_rh * dt))
        u_rh = 7.0 * e_rh + 0.040 * self.i_rh + 45.0 * d_rh
        return heat, vent, max(0.0, min(1.0, u_rh)), max(0.0, min(1.0, -u_rh))


class Fuzzy:
    name = "Fuzzy"

    def __init__(self):
        self.u_t = 0.0
        self.u_rh = 0.0
        self.h_t = 0.0
        self.h_rh = 0.0

    def __call__(self, e_t, e_rh, dt):
        # temperature loop: error over +-8 K, rate over +-0.08 K/s
        e_n = max(-1.0, min(1.0, e_t / 6.0))
        de_n = max(-1.0, min(1.0, (e_t - self.h_t) / dt / 0.08))
        self.h_t = e_t
        du = fuzzy_increment(e_n, de_n)
        if abs(du) > 0.02:
            self.u_t = max(-1.0, min(1.0, self.u_t + 0.52 * du))

        # humidity loop: error over +-0.25 RH, rate over +-0.004 RH/s
        e_rn = max(-1.0, min(1.0, e_rh / 0.25))
        dr_n = max(-1.0, min(1.0, (e_rh - self.h_rh) / dt / 0.004))
        self.h_rh = e_rh
        du_rh = fuzzy_increment(e_rn, dr_n)
        # positional output: zero error -> zero actuator demand (no wind-up)
        if abs(e_rh) < 0.012:
            self.u_rh = 0.0
        else:
            self.u_rh = max(-1.0, min(1.0, 2.2 * du_rh))

        return (max(0.0, self.u_t), max(0.0, -self.u_t),
                max(0.0, self.u_rh), max(0.0, -self.u_rh))


# ----------------------------------------------------------------------------
# Simulation
# ----------------------------------------------------------------------------
def make_noise(seed=7):
    """Pre-generate the sensor-noise sequence once, so that every controller
    (and the MATLAB port) replays exactly the same disturbance."""
    rng = np.random.default_rng(seed)
    return rng.normal(0.0, 0.12, N), rng.normal(0.0, 0.006, N)


def run(ctrl, noise_t=None, noise_rh=None):
    if noise_t is None:
        noise_t, noise_rh = make_noise()
    t_in, rh_in = 20.0, 0.70
    a_heat = a_vent = a_hum = a_dehum = 0.0   # actuator states (first-order lag)
    trace = []
    energy = {"heat": 0.0, "fan": 0.0, "hum": 0.0, "dehum": 0.0}
    tv = 0.0
    prev = (0.0, 0.0, 0.0, 0.0)
    lag = DT / 90.0                            # 90 s actuator time constant

    for k in range(N):
        t_s = k * DT / 3600.0
        t_out, solar, rh_out = outdoor(t_s)
        t_sp, rh_sp = setpoint(t_s)

        # measured signals (sensor noise is identical for every controller)
        e_t = t_sp - (t_in + noise_t[k])
        e_rh = rh_sp - (rh_in + noise_rh[k])

        c_heat, c_vent, c_hum, c_dehum = ctrl(e_t, e_rh, DT)

        a_heat += (c_heat - a_heat) * lag
        a_vent += (c_vent - a_vent) * lag
        a_hum += (c_hum - a_hum) * lag
        a_dehum += (c_dehum - a_dehum) * lag
        uh, uv, uhu, ude = a_heat, a_vent, a_hum, a_dehum
        # hardware interlock: heater and ventilation fan never run together
        if uh > 0.05:
            uv = 0.0

        q_solar = SOLAR_TRANS * SHADE_ALBEDO * solar * A_FLOOR
        q_transp = EVAP_LOAD * q_solar
        q_loss = UA_LOSS * (t_in - t_out)          # positive = heat leaving
        q_heat = P_HEAT_MAX * uh
        ach = ACH_FAN_MAX * uv
        q_vent = RHO_CP * V_AIR * ach / 3600.0 * (t_in - t_out)  # positive = cooling
        q_pad = P_PAD_MAX * uv          # fan-pad evaporative cooling

        dT = (q_heat - q_loss + q_solar - q_transp - q_vent - q_pad) * DT / C_THERMAL
        t_in = t_in + dT

        # humidity: first-order balance (transpiration, ventilation, actuators)
        d_rh = (0.55 * (rh_out - rh_in) * ach / 12.0
                + 0.020 * (q_solar / 30000.0) * (1.0 - rh_in)
                + 0.055 * uhu - 0.070 * ude) * DT / 3600.0
        rh_in = max(0.20, min(0.98, rh_in + d_rh))

        energy["heat"] += P_HEAT_MAX * uh * DT
        energy["fan"] += P_FAN_MAX * uv * DT
        energy["hum"] += P_HUM_MAX * uhu * DT
        energy["dehum"] += P_DEHUM_MAX * ude * DT

        now = (uh, uv, uhu, ude)
        tv += sum(abs(a - b) for a, b in zip(prev, now))
        prev = now

        if k % 30 == 0:  # 15-min samples
            trace.append({
                "t_h": round(t_s, 3),
                "T_in": round(t_in, 4),
                "RH_in": round(rh_in, 4),
                "T_sp": t_sp,
                "T_out": round(t_out, 4),
                "heat": round(uh, 4),
                "vent": round(uv, 4),
            })

    return trace, energy, tv


def metrics(trace, energy, tv):
    t = np.array([p["t_h"] for p in trace])
    ti = np.array([p["T_in"] for p in trace])
    sp = np.array([p["T_sp"] for p in trace])
    rh = np.array([p["RH_in"] for p in trace])
    mask = t > 18.0  # discard 18 h warm-up
    err = ti[mask] - sp[mask]
    rh_err = rh[mask] - RH_TARGET
    return {
        "temp_rmse": round(float(np.sqrt(np.mean(err ** 2))), 3),
        "temp_mae": round(float(np.mean(np.abs(err))), 3),
        "temp_max_dev": round(float(np.max(np.abs(err))), 3),
        "rh_rmse_pct": round(float(np.sqrt(np.mean(rh_err ** 2))) * 100, 2),
        "energy_kwh": round(sum(energy.values()) / 3.6e6, 2),
        "actuator_travel": round(float(tv) / HOURS * 24, 1),
        "energy_breakdown_kwh": {k: round(v / 3.6e6, 2) for k, v in energy.items()},
    }


def main():
    results, traces = {}, {}
    noise_t, noise_rh = make_noise()
    for factory in (OnOff, PID, Fuzzy):
        ctrl = factory()
        tr, en, tv = run(ctrl, noise_t, noise_rh)
        traces[ctrl.name] = tr
        results[ctrl.name] = metrics(tr, en, tv)

    grid = [[round(fuzzy_increment(float(e), float(de)), 3)
             for de in np.linspace(-1, 1, 11)]
            for e in np.linspace(-1, 1, 11)]

    blob = {
        "climate": {"T_sp_day": TARGET_DAY, "T_sp_night": TARGET_NIGHT,
                    "RH_sp": RH_TARGET, "outdoor_range": [5.0, 23.0]},
        "results": results,
        "traces": traces,
        "fuzzy_surface": grid,
        "rule_table": RULE_TEMP.tolist(),
        "terms": TERMS,
    }
    with open(DATA / "sim_results.json", "w", encoding="utf-8") as f:
        json.dump(blob, f, ensure_ascii=False, indent=1)

    # disturbance trace for the MATLAB port -- guarantees identical inputs
    with open(DATA / "disturbance.csv", "w", encoding="utf-8", newline="") as f:
        f.write("k,noise_T,noise_RH\n")
        for k in range(N):
            f.write(f"{k},{noise_t[k]:.12f},{noise_rh[k]:.12f}\n")

    print(f"{'controller':<10}{'RMSE K':>8}{'MAE K':>7}{'MAXdev':>8}"
          f"{'RH %':>7}{'kWh':>8}{'switch':>8}")
    for k, m in results.items():
        print(f"{k:<10}{m['temp_rmse']:>8.3f}{m['temp_mae']:>7.3f}"
              f"{m['temp_max_dev']:>8.3f}{m['rh_rmse_pct']:>7.2f}"
              f"{m['energy_kwh']:>8.2f}{m['actuator_travel']:>9.1f}")
    print("\nenergy breakdown:", json.dumps(
        {k: v["energy_breakdown_kwh"] for k, v in results.items()}, indent=1))


if __name__ == "__main__":
    main()
