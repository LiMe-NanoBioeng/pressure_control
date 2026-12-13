# -*- coding: utf-8 -*-
"""
Post-run check of a priming sequence, from the exp data CSV written by main.py.

For every closed-loop ('u' mode, setpoint > 0) step it reports
  - flow stability: median flow, coefficient of variation, fraction of time
    within +/-BAND of the setpoint (after a SETTLE_S settling period),
  - the pressure-flow relation: hydraulic resistance R = (P - P0) / Q in
    kPa/(uL/min), where P0 is the baseline pressure during the rest
    (0 setpoint) steps,
and flags
  - no flow (line blocked / reservoir empty),
  - unstable flow (low in-band fraction or high CV),
  - R drifting within a step (bubble trapped/cleared, progressive clogging),
  - a valve whose R is far from the other valves' (blocked/kinked or
    leaking/disconnected line) -- judged on each valve's LAST active step,
    i.e. after its line has been filled.

It then suggests sequence-file tolerances per reservoir type (steps sharing
PID parameters) and flow rate, learned from the normal-looking test steps:
the flow watchdog '<tol>per,<duration>s' (by replaying the watchdog on the
recorded flow) and the pressure ceiling '<kPa>kPa,<duration>s', plus one
sequence-wide pressure header line.

Nothing here aborts anything; it only produces text. main.py runs it at the
end of a sequence whose file has a 'report' header line, and posts the result
to the log/Slack. It can also be run offline:

    python priming_report.py <exp csv> [<exp csv> ...]

Needs the CSV format with a header row and the 'step' / 'target_flow'
columns (older files can't be segmented into steps).
"""

import csv
import os
import sys

import numpy as np

SETTLE_S = 10.0        # ignore the first seconds of each step (PID settling, line filling)
BAND = 0.20            # +/- fraction of setpoint counted as "in band"
MIN_IN_BAND = 0.80     # flag if less than this fraction of the settled step is in band
MAX_CV = 0.15          # flag if flow std/mean exceeds this
NO_FLOW_FRAC = 0.10    # flag "no flow" if median flow < this fraction of setpoint
R_DRIFT = 0.50         # flag if R changes by more than this between the step's 1st and 2nd half
R_OUTLIER = 2.0        # flag a valve whose R is >x or <1/x the median R across valves
MIN_FLOW_FOR_R = 1.0   # uL/min; R is undefined below this


def load_csv(path):
    """Returns {column name: float array}, or None if the file has no header
    with the columns this report needs."""
    with open(path, 'r', newline='') as fh:
        rows = list(csv.reader(fh))
    if not rows or not rows[0] or rows[0][0] != 'time_s':
        return None
    names = [n for n in rows[0] if n]
    if 'step' not in names or 'target_flow' not in names:
        return None
    data = []
    for r in rows[1:]:
        try:
            data.append([float(x) for x in r[:len(names)]])
        except ValueError:
            continue
    data = np.array([d for d in data if len(d) == len(names)])
    if data.size == 0:
        return None
    return {n: data[:, i] for i, n in enumerate(names)}


def _resistance(p, q, p0):
    ok = q > MIN_FLOW_FOR_R
    if ok.sum() < 3:
        return float('nan')
    return float((np.median(p[ok]) - p0) / np.median(q[ok]))


def analyze(path, step_texts=None, history=None):
    """Returns (lines, n_warnings). step_texts: optional list of the
    sequence's step strings (index 0 = step 1), used to label steps.
    history: flow_history rows; None = update the cache and load it."""
    d = load_csv(path)
    if d is None:
        return ([f"Priming report: {path} has no header with step/target_flow columns -- "
                 "record with the current MiSA version to get a report."], 0)
    t, flow, step, target = d['time_s'], d['flow_rate'], d['step'], d['target_flow']
    valve = d['valve_num']
    p = d['pressure_ch1_kPa']

    # baseline pressure: settled part of the rest (setpoint 0) steps
    rest = np.zeros(len(t), dtype=bool)
    for k in np.unique(step[step > 0]):
        idx = np.where((step == k) & (target <= 0))[0]
        if len(idx):
            rest[idx[t[idx] - t[idx[0]] >= SETTLE_S / 2]] = True
    p0 = float(np.median(p[rest])) if rest.any() else 0.0

    lines, warnings = [], []
    records = []       # one dict per judged active step, for the tolerance suggestions
    bad_valves = set() # valves flagged as resistance outliers
    outliers = []      # (valve, text) cross-valve resistance outliers within this run
    per_valve_r = {}   # valve -> R of its last active step
    valve_group = {}   # valve -> PID field of that step (valves with the same PID share a reservoir type)
    for k in [int(x) for x in np.unique(step) if x > 0]:
        idx = np.where((step == k) & (target > 0))[0]
        if len(idx) < 5:
            continue
        sp = float(np.median(target[idx]))
        v = int(round(np.median(valve[idx])))
        label = f"Step {k} P{v:02d}"
        group = ''
        if step_texts and k - 1 < len(step_texts):
            label += f" ({step_texts[k - 1].strip()})"
            fields = step_texts[k - 1].strip().split(',')
            group = fields[3].strip() if len(fields) > 3 else ''
        settled = idx[t[idx] - t[idx[0]] >= SETTLE_S]
        if len(settled) < 5:
            lines.append(f"{label}: too short to judge (<{SETTLE_S:.0f}s after settling)")
            continue
        rec = {'step': k, 'valve': v, 'group': group, 'sp': sp, 'idx': idx, 'settled': settled, 'ok': True}
        records.append(rec)
        n_warn = len(warnings)
        q, pp = flow[settled], p[settled]
        q_med = float(np.median(q))
        cv = float(np.std(q) / np.mean(q)) if np.mean(q) > 0 else float('inf')
        in_band = float(np.mean(np.abs(q - sp) <= BAND * sp))
        r = _resistance(pp, q, p0)
        half = len(settled) // 2
        r1 = _resistance(pp[:half], q[:half], p0)
        r2 = _resistance(pp[half:], q[half:], p0)
        lines.append(
            f"{label}: set {sp:g} uL/min, flow median {q_med:.1f} (CV {cv * 100:.0f}%, "
            f"{in_band * 100:.0f}% within +/-{BAND * 100:.0f}%), pressure median "
            f"{np.median(pp):.1f} kPa (max {np.max(pp):.1f}), R {r:.3f} kPa/(uL/min)"
        )
        if q_med < NO_FLOW_FRAC * sp:
            warnings.append(f"{label}: almost no flow ({q_med:.1f} uL/min at "
                            f"{np.median(pp):.1f} kPa) -- line blocked or reservoir empty?")
            rec['ok'] = False
            continue
        if in_band < MIN_IN_BAND or cv > MAX_CV:
            warnings.append(f"{label}: unstable flow -- only {in_band * 100:.0f}% of the time "
                            f"within +/-{BAND * 100:.0f}% of setpoint, CV {cv * 100:.0f}% "
                            "(air bubbles, PID tuning?)")
        if np.isfinite(r1) and np.isfinite(r2) and r1 > 0 and abs(r2 - r1) / r1 > R_DRIFT:
            trend = "rising (clogging / bubble trapped?)" if r2 > r1 else "falling (bubble cleared?)"
            warnings.append(f"{label}: resistance {trend} within the step: "
                            f"{r1:.3f} -> {r2:.3f} kPa/(uL/min)")
        rec['ok'] = len(warnings) == n_warn
        if np.isfinite(r):
            per_valve_r[v] = r
            valve_group[v] = group

    # compare R only among valves sharing PID parameters (= same reservoir
    # type, e.g. big bottles vs small tubes), since their lines differ
    for group in sorted(set(valve_group.values())):
        members = {v: r for v, r in per_valve_r.items() if valve_group[v] == group}
        names = ",".join(f"P{v:02d}" for v in sorted(members))
        if len(members) < 3:
            lines.append(f"Resistance not compared for {names}: fewer than 3 valves with PID {group or '(default)'}")
            continue
        r_med = float(np.median(list(members.values())))
        lines.append(f"Median resistance of {names} (PID {group or '(default)'}): {r_med:.3f} kPa/(uL/min) "
                     f"(baseline P0 {p0:.2f} kPa)")
        if r_med > 0:
            for v, r in sorted(members.items()):
                if r > R_OUTLIER * r_med:
                    outliers.append((v, f"P{v:02d}: resistance {r:.3f} is {r / r_med:.1f}x the median of {names} "
                                        "-- partially blocked / kinked line?"))
                elif r < r_med / R_OUTLIER:
                    outliers.append((v, f"P{v:02d}: resistance {r:.3f} is {r / r_med:.2f}x the median of {names} "
                                        "-- leak / disconnected line / bypass?"))

    # per-step features of the test steps (each valve's first active step
    # fills a dry line and is left out), for the history comparison and
    # the tolerance suggestions
    import flow_history
    first = {}
    for r in records:
        first.setdefault(r['valve'], r['step'])
    tests = [r for r in records if r['step'] != first[r['valve']]]
    for r in tests:
        r['feat'] = flow_history.step_features(t[r['idx']], flow[r['idx']], p[r['idx']], r['sp'], p0)

    if history is None:
        try:
            flow_history.update_history()
            history = flow_history.load_history()
        except Exception as e:
            lines.append(f"History not available: {e}")
            history = []
    me = os.path.basename(path)
    history = [h for h in history if h['csv'] != me]
    hist_lines, judged = _compare_history(tests, history, warnings, flow_history)
    lines += hist_lines
    # a valve's own history beats comparing it with the other valves in this
    # run (lines differ per valve), so keep cross-valve outliers only for
    # valves that couldn't be judged against their history
    for v, text in outliers:
        if v not in judged:
            warnings.append(text)
            bad_valves.add(v)
        else:
            lines.append(f"(cross-valve note, superseded by P{v:02d}'s history: {text})")
    bad_valves |= {v for v, ok in judged.items() if not ok}

    head = (f"Priming report ({path}): {len(warnings)} warning(s)" if warnings
            else f"Priming report ({path}): no anomaly found")
    out = [head] + lines
    if warnings:
        out += ["WARNINGS:"] + [f"  ! {w}" for w in warnings]
    out += _suggest_tolerances(tests, bad_valves, history)
    return out, len(warnings)


def _compare_history(tests, history, warnings, flow_history):
    """Judges each test step against past steps of the same valve and setpoint.
    Returns (lines, {valve: True if all its judged steps were normal})."""
    judged = {}
    if not history:
        return ["HISTORY: no past runs to compare with (run 'python flow_history.py')"], judged
    out = [f"HISTORY ({len(history)} past closed-loop steps; normal = 5-95th percentile of the "
           f"last {flow_history.RECENT_N} steps of the same valve & setpoint):"]
    for r in tests:
        if r.get('feat') is None:
            continue
        past = flow_history.select(history, r['valve'], r['sp'])
        tag = f"P{r['valve']:02d} @ {r['sp']:g} uL/min (step {r['step']})"
        if len(past) < flow_history.MIN_HISTORY:
            out.append(f"  {tag}: only {len(past)} past steps -- not judged")
            continue
        text, bad = flow_history.compare(r['feat'], past)
        out.append(f"  {tag} vs {len(past)} past steps: {text}")
        for b in bad:
            warnings.append(f"{tag}: {b} (vs {len(past)} past steps)")
        judged[r['valve']] = judged.get(r['valve'], True) and not bad
    return out, judged


# ----------------------------------------------------------------------
# Tolerance suggestions
# ----------------------------------------------------------------------
# Derived from the normal-looking "test" steps (every active step except each
# valve's first one, which fills a dry line), grouped by PID parameters
# (= reservoir type) and setpoint, so e.g. small tubes (sharp overshoot, fast
# recovery) and big bottles (slow, no overshoot) get their own values.
WATCHDOG_OCCUPANCY = 0.7   # must match main.STABILITY_OCCUPANCY (trip if >= this fraction of the window is out of band)
OCCUPANCY_MARGIN = 0.5     # suggest settings where normal runs reach at most this fraction of the trip level
SUGGEST_TOLS = (10, 15, 20, 25, 30, 40, 50, 75)   # candidate flow tolerances [%]
SUGGEST_WINDOWS = (5, 10, 15, 20, 30)             # candidate watchdog durations [s]
P_MARGIN = 1.5             # pressure ceiling = this x the settled pressure (rounded up to 5 kPa)
P_MIN_DURATION_S = 10      # shortest suggested pressure-ceiling duration


def _ceil_to(x, step):
    return step * int(np.ceil(x / step - 1e-9))


def _max_occupancy(t, q, sp, tol, window):
    """Replays main._check_flow_stability on one step: arm at the first
    in-band sample, then return the worst out-of-band fraction of any
    trailing `window`. None = never armed; nan = step too short to judge."""
    inb = np.abs(q - sp) <= tol * sp
    if not inb.any():
        return None
    a = int(np.argmax(inb))
    t, inb = t[a:], inb[a:]
    cum = np.concatenate([[0.0], np.cumsum(np.diff(t) * ~inb[:-1])])  # bad time from t[0] to t[i]
    ends = np.where(t - t[0] >= window)[0]
    if not len(ends):
        return float('nan')
    starts = np.searchsorted(t, t[ends] - window)
    return float(np.max((cum[ends] - cum[starts]) / window))


def _longest_run(t, mask):
    """Longest continuous time [s] for which mask is True."""
    best, start = 0.0, None
    for i, m in enumerate(mask):
        if m and start is None:
            start = t[i]
        elif not m and start is not None:
            best, start = max(best, t[i] - start), None
    if start is not None:
        best = max(best, t[-1] - start)
    return best


SUGGEST_COVERAGE = 0.95    # suggested settings must keep this fraction of past+current steps from tripping


def _pct(values, q):
    v = np.array(values, dtype=float)
    v = v[np.isfinite(v)]
    return float(np.percentile(v, q)) if len(v) else float('nan')


def _suggest_tolerances(tests, bad_valves, history):
    """Pools this run's normal test steps with past steps of the same PID
    (= reservoir type) and setpoint, and suggests the tightest settings that
    SUGGEST_COVERAGE of them would have passed."""
    pool = [dict(r['feat'], valve=r['valve'], pid=r['group'], sp=r['sp'], src='now') for r in tests
            if r.get('feat') and r['ok'] and r['valve'] not in bad_valves]
    keys = sorted({(r['pid'], r['sp']) for r in pool})
    pool += [dict(h, src='past') for h in history if (h['pid'], h['sp']) in keys]
    if not pool:
        return ["SUGGESTED TOLERANCES: no normal test steps to learn from"]
    out = [f"SUGGESTED TOLERANCES (this run + past steps with the same PID & setpoint; settings that "
           f"{SUGGEST_COVERAGE:.0%} of them pass; use 'a' to abort or 'l' to only log):"]
    thresholds, durations = [], []
    for pid, sp in keys:
        steps = [r for r in pool if r['pid'] == pid and r['sp'] == sp]
        n_now = sum(r['src'] == 'now' for r in steps)
        names = ",".join(f"P{int(v):02d}" for v in sorted({r['valve'] for r in steps}))

        # flow watchdog: tightest tolerance, then shortest window, that keeps
        # SUGGEST_COVERAGE of the steps well below the trip level
        limit = OCCUPANCY_MARGIN * WATCHDOG_OCCUPANCY
        flow_txt = "flow: no candidate fits (too unstable, or steps too short to judge) -- check PID"
        for tol in SUGGEST_TOLS:
            found = None
            for window in SUGGEST_WINDOWS:
                occ = np.array([r[f"occ_{tol}_{window}"] for r in steps], dtype=float)
                occ = occ[~np.isnan(occ)]   # nan = step too short for this window
                if len(occ) < 3:
                    continue
                passed = float(np.mean(occ <= limit))   # inf (never armed) fails
                if passed >= SUGGEST_COVERAGE:
                    found = (window, passed, _pct(occ[np.isfinite(occ)], 95))
                    break
            if found:
                flow_txt = (f"flow: {tol}per,{found[0]}s ({found[1]:.0%} pass; 95th-pct worst window "
                            f"{found[2]:.0%} out of band, trips at {WATCHDOG_OCCUPANCY:.0%})")
                break

        # pressure ceiling: margin over the settled pressure; duration long
        # enough to ride out the normal start-up overshoot above it
        settled_p = _pct([r['p95'] for r in steps], 95)
        thr = max(5, _ceil_to(P_MARGIN * settled_p, 5))
        dur = max(P_MIN_DURATION_S, _ceil_to(2 * _pct([r['run_above_s'] for r in steps], 95), 5))
        thresholds.append(thr)
        durations.append(dur)
        out.append(f"  PID {pid or '(default)'} [{names}] @ {sp:g} uL/min, {n_now} now + {len(steps) - n_now} past steps -> "
                   f"{flow_txt}; pressure: {thr}kPa,{dur}s")
        out.append(f"      behaviour: reaches +/-{BAND:.0%} in {_pct([r['arm_s'] for r in steps], 50):.0f}s "
                   f"(95th pct {_pct([r['arm_s'] for r in steps], 95):.0f}s), flow overshoot "
                   f"{_pct([r['overshoot'] for r in steps], 50):+.0%}, settled pressure "
                   f"{_pct([r['p_med'] for r in steps], 50):.1f} kPa, start-up peak "
                   f"{_pct([r['p_peak'] for r in steps], 50):.1f} kPa (95th pct {_pct([r['p_peak'] for r in steps], 95):.1f})")

    # the pressure ceiling is a single sequence-wide header line, so it has
    # to tolerate the highest group/rate
    out.append(f"  Sequence-wide pressure header covering all of the above: "
               f"a{max(thresholds)}kPa,{max(durations)}s")
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for csv_path in sys.argv[1:]:
        print("\n".join(analyze(csv_path)[0]))
        print()
