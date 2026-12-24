#!/usr/bin/env python3
"""Torque and power of the original, modified and custom engines with pressure waves in their pipes. See README.md.

    python3 tools/airflow/airflow.py --check       numerical checks and the KTM comparison (about 20 seconds)
    python3 tools/airflow/airflow.py --samples     every engine with every set of sampled inputs; writes samples.csv and inlet-length.csv (about 15 minutes).
                                                   Engine names after it limit the run to those engines
    python3 tools/airflow/airflow.py               reads samples.csv; writes results.md, curves.csv and torque-power.png
"""
import csv
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import wave
from wave import cyl

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "inputs.json").read_text())
BASE = json.loads((cyl.HERE / "inputs.json").read_text())
SHARED = {k: cyl.value(v, k) for k, v in BASE["shared"].items()}
FIXED = {k: cyl.value(v, k) for k, v in SPEC["fixed"].items()}
HP = 745.7


def held(entry):
    """A figure that another tool or the model defines."""
    if "file" not in entry: return cyl.value(entry, "tunings")
    d = json.loads((HERE.parents[1] / entry["file"]).read_text())
    for k in entry["keys"]: d = d[k]
    return cyl.value(d, ".".join(entry["keys"]))


TUNING = {k: held(v) for k, v in SPEC["tunings"].items() if k != "_note"}
CAP, FIRING = TUNING["torque_limit"], TUNING["firing"]
LIMITER = {n: (int(TUNING[f"{n}_limiter"]), int(TUNING["adventure_limiter"])) for n in ("modified", "custom")}        # sport, adventure
THROAT = json.loads((HERE.parents[1] / "model/shared.json").read_text())["dimensions"]
_tables = {}


def tables(phi):
    if phi not in _tables: _tables[phi] = cyl.gas_tables(phi)
    return _tables[phi]


def flow_curve(port, pocket="as drawn"):
    """Effective area over the area of the valve heads, against lift over head diameter, from the CFD of the port."""
    end = "-relieved" if pocket == "relieved" else ""
    rows = [r for r in csv.DictReader(open(HERE / "cfd/port_flow.csv")) if r["case"] == f"{port}-{float(r['lift_mm'])}{end}"]
    head = cyl.value(BASE["engines"]["custom"][f"{port}_valve"], port)
    p = sorted((float(r["lift_mm"]) / head, float(r["valve_area_coefficient"])) for r in rows)
    x, c = np.array([(0, 0)] + p).T
    return np.r_[x, 1.0], np.r_[c, c[-1]]


def areas(lift, head, port, scale, pocket="relieved"):
    """Effective area of both valves of one kind, m2. lift in mm."""
    x, c = flow_curve(port, pocket)
    return 2 * math.pi / 4 * (head / 1000) ** 2 * scale * np.interp(lift / head, x, c)


def ratio(name):
    """Compression ratio. Opening the custom head's valve pockets adds volume to its chamber."""
    spec = SPEC["engines"][name]; like = BASE["engines"][spec["like"]]
    given = held(spec["compression_ratio"] or like["compression_ratio"])
    if name != "custom_relieved": return given
    vd = cyl.Engine(spec["like"], BASE, SHARED).vd
    return 1 + vd / (vd / (given - 1) + sum(SPEC["relief_volume_cc"]["value"]) * 1e-6)


def engine(name, flow=1.0, original_head=1.0):
    spec = SPEC["engines"][name]; e = cyl.Engine(spec["like"], BASE, SHARED)
    k = flow * (original_head if spec["original_head"] else 1.0); g = e.g
    vol = e.vol - e.vol[0] + e.vd / (ratio(name) - 1)
    li, le = (x * 1000 for x in e.lift)
    return dict(deg=e.deg, vol=vol, ain=areas(li, g["inlet_valve"], "inlet", k, spec["pocket"]), aex=areas(le, g["exhaust_valve"], "exhaust", k, spec["pocket"]),
                stroke=g["stroke"] / 1000, geo=e.geo, throttle=g["throttle"])


def twin(q, throttle, joined=True, cell=None, hotter=0.0, throttle_loss=None):
    """The two-cylinder network. q holds one value for each sampled input."""
    gi, ge = FIXED["gamma"]; pa, ta = FIXED["ambient"]; ta += hotter
    fresh = dict(gas="fresh", gamma=gi, start_temperature=ta); hot = dict(gas="burned", gamma=ge, wall=FIXED["exhaust_wall"], heat=FIXED["exhaust_heat"], start_temperature=900)
    J = FIXED["join"]; din, dex = FIXED["inlet_face"], FIXED["exhaust_face"]; tin, tex = (math.sqrt(2) * THROAT[k]["value"] for k in ("in_throat", "ex_throat")); pipes = {"snorkel": dict(fresh, segments=[[80, q["snorkel_d"], q["snorkel_d"]]], ends=["air", "volume:airbox"], wall=ta)}
    for i in (0, 1):
        # 52 mm of twin branches (as one bore of the same area), 46 mm of face bore, then the throttle body and trumpet
        pipes[f"inlet{i}"] = dict(fresh, segments=[[q["inlet_outside_head"], throttle, throttle], [46, din, din], [52, tin, tin]], ends=["volume:airbox", f"inlet:{i}"],
                                  loss=[FIXED["throttle_loss"] if throttle_loss is None else throttle_loss, 0.0], wall=q["charge_wall"] + hotter, side_by_side=1.4)
        L = q["front_pipe"] if i == 0 else q["rear_pipe"]
        pipes[f"exhaust{i}"] = dict(hot, segments=[[44, tex, dex], [30, dex, q["pipe_d"]], [L - 74, q["pipe_d"], q["pipe_d"]]], ends=[f"exhaust:{i}", "volume:join" if joined else f"volume:can{i}"])
    can = dict(gas="burned", gamma=ge, start_temperature=800)
    vols = {"airbox": dict(litres=q["airbox"], gas="fresh", gamma=gi, start_temperature=ta)}
    if joined:
        pipes["down"] = dict(hot, segments=[[J[1], J[2], J[2]]], ends=["volume:join", "volume:can"]); vols["join"] = dict(can, litres=J[0]); vols["can"] = dict(can, litres=q["silencer"])
        pipes["tail"] = dict(hot, segments=[[150, q["tail_d"], q["tail_d"]]], ends=["volume:can", "air"], loss=[0.5, 0.0])
    else:
        for i in (0, 1):
            vols[f"can{i}"] = dict(can, litres=q["silencer"] / 2)
            pipes[f"tail{i}"] = dict(hot, segments=[[150, q["tail_d"] / 1.3, q["tail_d"] / 1.3]], ends=[f"volume:can{i}", "air"], loss=[0.5, 0.0])
    return wave.Network(dict(pressure=pa, temperature=ta, pipes=pipes, volumes=vols), tables(SHARED["equivalence_ratio"]), cell or FIXED["cell"])


def run(name, q, rpm, joined=True, cell=None, centre=None, record=0, cycles=30, hotter=0.0, throttle_loss=None):
    e = engine(name, q["flow"], q["original_head"])
    s = dict(SHARED, friction=[x * q["friction"] for x in SHARED["friction"]])
    return wave.run(twin(q, e["throttle"], joined, cell, hotter, throttle_loss), rpm, e, s, [0.0, -FIRING % 720.0], q["burn"], SHARED["burn_centre"] if centre is None else centre, record=record, cycles=cycles)


def sample_sets():
    """Latin hypercube over the sampled inputs, the same for every engine. The seed is fixed."""
    n = SPEC["samples"]; rng = np.random.default_rng(172); keys = list(SPEC["sampled"])
    cols = [(rng.permutation(n) + rng.random(n)) / n for _ in keys]; join = rng.permutation(n) % 2 == 0
    out = []
    for i in range(n):
        q = {}
        for k, c in zip(keys, cols):
            lo, hi = SPEC["sampled"][k]["range"]; q[k] = round(float(lo + (hi - lo) * c[i]), 4)
        out.append((q, bool(join[i])))
    return out


def one(job):
    i, name, rpm = job; q, joined = sample_sets()[i]
    r = run(name, q, rpm, joined); c = r["cylinders"]
    return dict(sample=i, joined=int(joined), **q, engine=name, rpm=rpm, torque_Nm=round(r["torque"], 2), power_kW=round(r["power"] / 1000, 2), volumetric_efficiency=round(r["ve"], 3),
                peak_pressure_MPa=round(max(x["pmax"] for x in c) / 1e6, 2), residual=round(max(x["residual"] for x in c), 3), cycles=r["cycles"], energy_error=round(max(abs(x["energy"]) for x in c), 4))


def pool_csv(path, work, jobs, workers, keep=()):
    """Run the jobs and write their rows after the ones to keep."""
    with ProcessPoolExecutor(workers) as pool: rows = list(keep) + list(pool.map(work, jobs, chunksize=4))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)


LIMIT = {"original": 11000, "modified": LIMITER["modified"][0], "custom": LIMITER["custom"][0], "custom_relieved": LIMITER["custom"][0]}       # highest speed run, rpm


def lengths(workers):
    best = np.argsort(-weights(read_samples()))[:12]
    pool_csv(HERE / "inlet-length.csv", one_length, [(int(i), L, r) for i in best for L in SPEC["length_trial"]["value"] for r in SPEC["speeds"] if r <= 9000], workers)


def samples(workers, engines):
    """All engines, or only those named, keeping the others' rows. The inlet length trial needs every engine to be there."""
    path = HERE / "samples.csv"; keep = [r for r in csv.DictReader(open(path)) if r["engine"] not in engines] if path.exists() and set(engines) != set(SPEC["engines"]) else []
    pool_csv(path, one, [(i, n, r) for n in engines for i in range(SPEC["samples"]) for r in SPEC["speeds"] if r <= LIMIT[n]], workers, keep)
    if {r["engine"] for r in csv.DictReader(open(path))} == set(SPEC["engines"]): lengths(workers)


def one_length(job):
    i, L, rpm = job; q, joined = sample_sets()[i]
    return dict(sample=i, length_mm=L, rpm=rpm, torque_Nm=round(run("custom_relieved", dict(q, inlet_outside_head=L), rpm, joined)["torque"], 2))


def read_samples():
    """Torque by engine: an array of samples by speeds, missing where the engine is not run."""
    T = {n: np.full((SPEC["samples"], len(SPEC["speeds"])), np.nan) for n in SPEC["engines"]}
    for r in csv.DictReader(open(HERE / "samples.csv")): T[r["engine"]][int(r["sample"]), SPEC["speeds"].index(int(r["rpm"]))] = float(r["torque_Nm"])
    return T


def misses(T):
    """How far each sample's original engine is from the published torque and power, in tolerances."""
    P = SPEC["published"]; at = lambda n: T["original"][:, SPEC["speeds"].index(n)]
    t, h = P["torque"], P["power_hp"]
    return (at(t[1]) - t[0]) / t[2], (at(h[1]) * h[1] * math.pi / 30 / HP - h[0]) / h[2]


def weights(T):
    a, b = misses(T); w = np.exp(-0.5 * (a * a + b * b))
    return w / w.sum()


def quantile(x, w, q):
    o = np.argsort(x); c = np.cumsum(w[o]) - w[o] / 2
    return np.interp(q, c, x[o])


def bands(T, w):
    """Weighted median, and the range from 10 to 90% widened for the model's own error, for each engine and speed."""
    out = {}
    for n, x in T.items():
        rows = []
        for j, rpm in enumerate(SPEC["speeds"]):
            if rpm > LIMIT[n]: continue
            lo, mid, hi = quantile(x[:, j], w, [0.1, 0.5, 0.9]); e = 1.28 * SPEC["model_error"]["value"] * mid
            rows.append((rpm, mid - math.hypot(mid - lo, e), mid, mid + math.hypot(hi - mid, e)))
        out[n] = np.array(rows)
    return out


def title(n): return f"{SPEC['engines'][n]['label']}, {ratio(n):.3g}:1"


def hp(rpm, torque): return torque * rpm * math.pi / 30 / HP


def write_curves(B):
    cap, L = CAP, LIMITER
    with open(HERE / "curves.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["tune", "rpm", "throttle_area", "torque_Nm"])
        def put(tune, b, top, most=1e9):
            rpm = np.arange(2000, top + 1, 500)
            for r, t in zip(rpm, np.interp(rpm, b[:, 0], b[:, 2])): w.writerow([tune, r, 1.0, round(min(t, most), 1)])
        put("Original", B["original"], 11000)
        for n, name in (("modified", "Modified"), ("custom", "Custom")):
            put(f"{name} sport", B[n], L[n][0]); put(f"{name} adventure", B[n], L[n][1], cap)


def chart(B):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ink, soft, grid = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft, "axes.edgecolor": grid})
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.5), sharex=True, sharey="row", facecolor="#ffffff")
    show = (("original", "#257de0"), ("modified", "#f47230"), ("custom", "#00b894"))
    P = SPEC["published"]
    for k, (n, c) in enumerate(show):
        b = B[n]
        for row, f, unit in ((0, lambda r, t: t, "Torque at the crank, N m"), (1, hp, "Power at the crank, hp")):
            ax = axes[row, k]; ax.set_facecolor("#ffffff"); ax.grid(color=grid, lw=0.8); ax.set_axisbelow(True)
            for s in ax.spines.values(): s.set_visible(False)
            ax.fill_between(b[:, 0], f(b[:, 0], b[:, 1]), f(b[:, 0], b[:, 3]), color=c, alpha=0.2, lw=0)
            ax.plot(b[:, 0], f(b[:, 0], b[:, 2]), color=c, lw=2)
            if n == "custom":
                o = B["custom_relieved"]; ax.plot(o[:, 0], f(o[:, 0], o[:, 2]), color=c, lw=2, ls=(0, (4, 2)))
                ax.annotate("valve pockets\nopened out", (9000, f(9000, o[-1, 2])), xytext=(8, 0), textcoords="offset points", va="center", color=soft, fontsize=9)
                ax.annotate("as drawn", (9000, f(9000, b[-1, 2])), xytext=(8, 0), textcoords="offset points", va="center", color=soft, fontsize=9)
            if n == "original":
                x, y = (P["torque"][1], P["torque"][0]) if row == 0 else (P["power_hp"][1], P["power_hp"][0])
                ax.plot(x, y, "o", ms=8, color=ink, mec="#ffffff", mew=2); ax.annotate("published", (x, y), xytext=(0, -16), textcoords="offset points", ha="center", color=soft)
            if n != "original":
                for lim, what in zip(LIMITER[n], ("sport", "adventure")):
                    ax.axvline(lim, color=soft, lw=1, ls=(0, (4, 3)))
                    if row == 0: ax.text(lim - 90, 1.5, f"{what} limiter", rotation=90, ha="right", va="bottom", color=soft, fontsize=9)
            if k == 0: ax.set_ylabel(unit)
            if row == 1: ax.set_xlabel("Engine speed, rpm")
            if row == 0: ax.set_title(title(n), loc="left", color=ink, fontsize=11)
            ax.set_ylim(0); ax.tick_params(length=0)
    fig.suptitle("Full-throttle torque and power, calculated. The line is the middle estimate and the band runs from 10 to 90%. No engine has been measured.", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(); fig.savefig(HERE / "torque-power.png", dpi=110); plt.close(fig)


def report():
    import checks
    T = read_samples(); w = weights(T); B = bands(T, w); a, b = misses(T); out = []; add = out.append
    unweighted = bands(T, np.full(len(w), 1 / len(w)))
    write_curves(B); chart(B)
    add("# Torque and power results\n\nWritten by `airflow.py` from `samples.csv`. Every figure is calculated unless it is marked otherwise. No engine has been measured.\n")
    add("## Checks\n\n| Check | Result | Pass |\n|---|---|---|")
    done = checks.numerical()
    for what, got, ok in done: add(f"| {what} | {got} | {'yes' if ok else 'NO'} |")
    add("\n## Comparison with a measured engine\n\nThe KTM 510 single of a university race car, from a published thesis (`ktm510.json` gives the source). Nothing was adjusted to its torque. It was measured on a chassis dynamometer and the driveline loss was not removed.\n")
    add("| Friction formula | Inlet length | Mean error, 5,500 to 7,200 rpm | Typical error at one speed (root mean square) | Largest error |\n|---|---|---|---|---|")
    K = {}
    for f, inlet in (("thesis", None), ("own", None), ("thesis", 350)):
        r = K[f, inlet] = checks.ktm(f, inlet)
        add(f"| {'the thesis' if f == 'thesis' else 'tools/cylinder, unscaled'} | {'as published' if not inlet else '350 mm instead'} | {100 * r['mean_error']:+.0f}% | {100 * r['rms']:.0f}% | {100 * r['worst']:.0f}% |")
    r = K["thesis", None]
    add("\n| rpm | Measured, N m | Calculated, N m |\n|---|---|---|")
    for i in range(0, len(r["rpm"]), 3): add(f"| {r['rpm'][i]:,.0f} | {r['measured'][i]:.1f} | {r['model'][i]:.1f} |")
    add("\n## Match with the published figures for the original\n")
    P = SPEC["published"]; j, k = (SPEC["speeds"].index(P[x][1]) for x in ("torque", "power_hp")); t = T["original"]
    pw = hp(P["power_hp"][1], t[:, k])
    add(f"Before any weighting, the {len(w)} sets of inputs give the original {np.min(t[:, j]):.0f} to {np.max(t[:, j]):.0f} N m at {P['torque'][1]:,} rpm (middle {np.median(t[:, j]):.1f}) against a published {P['torque'][0]}, and {np.min(pw):.0f} to {np.max(pw):.0f} hp at {P['power_hp'][1]:,} rpm (middle {np.median(pw):.1f}) against a published {P['power_hp'][0]}. "
        f"Sets that come closer to both figures then count for more. The weighting leaves the equivalent of {1 / np.sum(w ** 2):.0f} equal sets. {int(np.sum((abs(a) <= 1) & (abs(b) <= 1)))} sets are within {P['torque'][2]} N m and {P['power_hp'][2]} hp of both.\n")
    add("## Full-throttle torque, N m\n\nMiddle estimate, with the 10 to 90% range in brackets. The range includes the input ranges and the model's own error of " + f"{100 * SPEC['model_error']['value']:.0f}%.\n")
    names = list(SPEC["engines"]); add("| rpm | " + " | ".join(title(n) for n in names) + " |\n|---|" + "---|" * len(names))
    for table, f in ((B, lambda r, x: x), (B, hp)):
        if f is hp: add("\n## Full-throttle power, hp\n\n| rpm | " + " | ".join(SPEC["engines"][n]["label"] for n in names) + " |\n|---|" + "---|" * len(names))
        for rpm in SPEC["speeds"]:
            cells = []
            for n in names:
                x = table[n][table[n][:, 0] == rpm]
                cells.append(f"{f(rpm, x[0, 2]):.1f} ({f(rpm, x[0, 1]):.0f} to {f(rpm, x[0, 3]):.0f})" if len(x) else "")
            add(f"| {rpm:,} | " + " | ".join(cells) + " |")
    add("\n## Differences between the engines\n\nEach set of inputs is applied to every engine, so an error that they share largely cancels here. The ranges are 10 to 90% of the sets and leave out the model's own error.\n\n| rpm | Modified less original, N m | Custom less modified, N m | Custom with pockets opened out less custom as drawn, N m |\n|---|---|---|---|")
    for i, rpm in enumerate(SPEC["speeds"]):
        cells = []
        for x, y in (("modified", "original"), ("custom", "modified"), ("custom_relieved", "custom")):
            d = T[x][:, i] - T[y][:, i]
            cells.append("" if np.isnan(d).any() else "{1:+.1f} ({0:+.1f} to {2:+.1f})".format(*quantile(d, w, [0.1, 0.5, 0.9])))
        add(f"| {rpm:,} | " + " | ".join(cells) + " |")
    cap, L = CAP, LIMITER
    add(f"\n## Sport and adventure tunings\n\nThe adventure tuning holds torque to {cap} N m. The last column is the highest power if the torque limit of {cap} N m could be held up to the limiter, which is the assumption in the design basis.\n\n| Engine and tuning | Limiter, rpm | Highest torque, N m | Highest power, hp | Power at a constant {cap} N m, hp |\n|---|---|---|---|---|")
    for n in ("modified", "custom"):
        for what, top, most in (("sport", L[n][0], 1e9), ("adventure", L[n][1], cap)):
            rpm = np.arange(2000, top + 1, 250); mid, lo, hi = (np.minimum(np.interp(rpm, B[n][:, 0], B[n][:, c]), most) for c in (2, 1, 3)); i, j = mid.argmax(), hp(rpm, mid).argmax()
            add(f"| {n.capitalize()}, {what} | {top:,} | {mid[i]:.1f} ({lo[i]:.0f} to {hi[i]:.0f}) at {rpm[i]:,} | {hp(rpm[j], mid[j]):.0f} ({hp(rpm[j], lo[j]):.0f} to {hp(rpm[j], hi[j]):.0f}) at {rpm[j]:,} | {hp(top, cap):.0f} |")
    add("\n## Inlet length outside the head\n\nCustom engine with the valve pockets opened out. Mean torque of the 12 sets that match the published figures best, with only this length changed.\n")
    X = {}
    for r in csv.DictReader(open(HERE / "inlet-length.csv")): X.setdefault((int(r["rpm"]), int(r["length_mm"])), []).append(float(r["torque_Nm"]))
    LL = SPEC["length_trial"]["value"]; add("| rpm | " + " | ".join(f"{x} mm" for x in LL) + " |\n|---|" + "---|" * len(LL))
    for rpm in SPEC["speeds"]:
        if (rpm, LL[0]) in X: add(f"| {rpm:,} | " + " | ".join(f"{np.mean(X[rpm, x]):.1f}" for x in LL) + " |")
    (HERE / "results.md").write_text("\n".join(out) + "\n")
    return all(ok for *_, ok in done)


if __name__ == "__main__":
    if "--samples" in sys.argv: samples(int(os.environ.get("WORKERS", os.cpu_count())), sys.argv[sys.argv.index("--samples") + 1:] or list(SPEC["engines"]))
    elif "--check" in sys.argv:
        import checks
        done = checks.numerical()
        for what, got, ok in done: print("pass" if ok else "FAIL", what + ":", got)
        r = checks.ktm(); print(f"KTM 510, not adjusted: mean error {100 * r['mean_error']:+.1f}%, root mean square {100 * r['rms']:.1f}%")
        sys.exit(not all(ok for *_, ok in done))
    else: sys.exit(not report())
