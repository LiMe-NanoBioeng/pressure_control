# -*- coding: utf-8 -*-
"""
Learns "normal" flow/pressure behaviour from past MiSA runs, for
priming_report to judge a new run against.

Past runs = the exp data CSVs plus the event logs (YYYYMMDDHHMMMiSA.log.txt)
under the dated folders in the home directory (~/YYYYMMDD/). The event log
gives each step's text (valve, setpoint, PID, stop condition); the data CSV
is split into steps at the >0.8 s gap MiSA leaves at every step change
(worker paused + time.sleep(1)). Each closed-loop step (mode 'u', setpoint
> 0) is matched to a CSV segment with the same valve, starting within the
logged minute, whose length (time-based stop) or pumped volume
(volume-based stop) agrees with the step -- unmatched steps are skipped.

In priming runs (log line "Priming report enabled", written by RunSequence)
each valve's first closed-loop step fills a dry line and is not learned.

Per matched step, the features from step_features() are cached in
HISTORY_FILE (one row per step), so later updates only parse new runs.

    python flow_history.py            # update the cache, print a summary
    python flow_history.py --rebuild  # re-parse everything

Data CSV layouts handled (no header row before the step/target columns
existed): 7 columns t,p1,p2,flow,vol,temp,valve (Jun 27 - Sep 4 2026),
6 columns t,p1,flow,vol,temp,valve (from Sep 11 2026), and the current
named-header format. Files without a valve column are skipped.
"""

import csv
import datetime as dtm
import glob
import os
import re
import sys
from os.path import expanduser

import numpy as np

import priming_report as pr

HOME = expanduser("~")
HISTORY_FILE = os.path.join(HOME, "MiSA_history.csv")
SEEN_FILE = os.path.join(HOME, "MiSA_history_seen.txt")  # event logs already processed
GAP_S = 0.8                 # sample gap marking a step change
RECENT_N = 50               # compare against at most this many most recent past steps
MIN_HISTORY = 5             # need this many past steps of the same valve & setpoint

_LOG_LINE = re.compile(r"^(\d{4}),(\d\d)/(\d\d), (\d\d):(\d\d); (.*)$")
_START = re.compile(r"\[START\] Step (\d+)/(\d+) starting: (.*?)( \| est\..*)?$")

FEATURES = ['dur_s', 'arm_s', 'overshoot', 'q_med', 'cv', 'in_band', 'p_med', 'p95', 'p_peak',
            'R', 'run_above_s']
OCC_KEYS = [f"occ_{tol}_{win}" for tol in pr.SUGGEST_TOLS for win in pr.SUGGEST_WINDOWS]
COLUMNS = ['csv', 'log', 'date', 'step', 'text', 'valve', 'sp', 'pid'] + FEATURES + OCC_KEYS


# ----------------------------------------------------------------------
# Features of one closed-loop step (shared with priming_report)
# ----------------------------------------------------------------------
def step_features(t, q, p, sp, p0):
    """t, q, p: the step's rows from its start (transient included).
    Returns a dict of FEATURES + OCC_KEYS, or None if too short."""
    t = t - t[0]
    settled = t >= pr.SETTLE_S
    if settled.sum() < 5:
        return None
    qs, ps = q[settled], p[settled]
    inb = np.abs(q - sp) <= pr.BAND * sp
    early = t <= 30.0
    p95 = float(np.percentile(ps, 95))
    feat = {
        'dur_s': float(t[-1]),
        'arm_s': float(t[np.argmax(inb)]) if inb.any() else float('nan'),
        'overshoot': float((np.max(q[early]) - sp) / sp),
        'q_med': float(np.median(qs)),
        'cv': float(np.std(qs) / np.mean(qs)) if np.mean(qs) > 0 else float('nan'),
        'in_band': float(np.mean(np.abs(qs - sp) <= pr.BAND * sp)),
        'p_med': float(np.median(ps)),
        'p95': p95,
        'p_peak': float(np.max(p)),
        'R': pr._resistance(ps, qs, p0),
        'run_above_s': pr._longest_run(t, p > pr.P_MARGIN * p95),
    }
    for tol in pr.SUGGEST_TOLS:
        for win in pr.SUGGEST_WINDOWS:
            o = pr._max_occupancy(t, q, sp, tol / 100.0, win)
            feat[f"occ_{tol}_{win}"] = float('inf') if o is None else o  # inf = never armed
    return feat


# ----------------------------------------------------------------------
# Parsing past runs
# ----------------------------------------------------------------------
def parse_step(text):
    """'P03,30u,360u,0.16;0.022;0.1,a50per,30s' -> dict, or None."""
    f = [x.strip() for x in text.strip().split(',')]
    if f and f[-1].lower() == 'img':
        f = f[:-1]
    try:
        valve = int(f[0][1:])
        sp, mode = float(f[1][:-1]), f[1][-1]
        term = f[2]
        stop, unit = float(term[:-1]), term[-1]
    except (ValueError, IndexError):
        return None
    return {'valve': valve, 'sp': sp, 'mode': mode, 'stop': stop, 'unit': unit,
            'pid': f[3] if len(f) > 3 else ''}


def read_log(path):
    """Returns (sequence start datetime, [(datetime, step text), ...], is_priming)."""
    start, steps, priming = None, [], False
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            m = _LOG_LINE.match(line.strip())
            if not m:
                continue
            ts = dtm.datetime(int(m[1]), int(m[2]), int(m[3]), int(m[4]), int(m[5]))
            if m[6].startswith("Sequence started"):
                start = start or ts
            if m[6].startswith("Priming report enabled") and not steps:
                priming = True
            s = _START.match(m[6])
            if s:
                steps.append((ts, s[3]))
    return start, steps, priming


def read_data_csv(path):
    """Returns dict t, p, q, vol, valve (arrays) or None."""
    with open(path, 'r', newline='') as fh:
        rows = list(csv.reader(fh))
    if not rows:
        return None
    if rows[0] and rows[0][0] == 'time_s':
        names = [n for n in rows[0] if n]
        idx = {n: names.index(n) for n in names}
        cols = (idx['time_s'], idx['pressure_ch1_kPa'], idx['flow_rate'], idx['volume_uL'], idx['valve_num'])
        rows = rows[1:]
    else:
        n = len([x for x in rows[0] if x != ''])
        if n == 7:
            cols = (0, 1, 3, 4, 6)
        elif n == 6 and os.path.basename(path)[:8] >= '20260911':
            cols = (0, 1, 2, 3, 5)
        else:
            return None   # no valve column
    data = []
    for r in rows:
        try:
            data.append([float(r[c]) for c in cols])
        except (ValueError, IndexError):
            continue
    if len(data) < 10:
        return None
    a = np.array(data)
    return {'t': a[:, 0], 'p': a[:, 1], 'q': a[:, 2], 'vol': a[:, 3], 'valve': a[:, 4]}


def _csv_start(path):
    m = re.search(r"(\d{8})_(\d{6})", os.path.basename(path))
    return dtm.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S") if m else None


def runs_from_log(log_path, csv_starts):
    """Yields feature rows for every matched closed-loop step of one event log."""
    seq_start, steps, priming = read_log(log_path)
    if seq_start is None or not steps:
        return
    filled = set()   # priming runs: each valve's first closed-loop step fills a dry line -> not learned
    cands = [(s, c) for s, c in csv_starts if s <= seq_start + dtm.timedelta(minutes=1)]
    if not cands:
        return
    c_start, csv_path = cands[-1]
    d = read_data_csv(csv_path)
    if d is None:
        return
    t, p, q, vol, valve = d['t'], d['p'], d['q'], d['vol'], d['valve']
    still = np.abs(q) < 1.0
    p0 = float(np.median(p[still])) if still.any() else 0.0
    bounds = np.concatenate([[0], np.where(np.diff(t) > GAP_S)[0] + 1, [len(t)]])
    segs = [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1) if bounds[i + 1] - bounds[i] >= 5]
    seg_abs = [c_start + dtm.timedelta(seconds=float(t[a])) for a, _ in segs]
    j = 0
    for k, (ts, text) in enumerate(steps, 1):
        st = parse_step(text)
        if not st or st['mode'] != 'u' or st['sp'] <= 0:
            continue
        for jj in range(j, len(segs)):
            a, b = segs[jj]
            off = (seg_abs[jj] - ts).total_seconds()
            if off < -30:
                continue
            if off > 90:
                break
            if int(round(np.median(valve[a:b]))) != st['valve']:
                continue
            if st['unit'] == 's':
                ok = abs((t[b - 1] - t[a]) - st['stop']) <= max(3.0, 0.05 * st['stop'])
            else:
                ok = abs((vol[b - 1] - vol[a]) - st['stop']) <= max(2.0, 0.1 * st['stop'])
            if not ok:
                continue
            feat = step_features(t[a:b], q[a:b], p[a:b], st['sp'], p0)
            j = jj + 1
            fill_step = priming and st['valve'] not in filled
            filled.add(st['valve'])
            if feat is not None and not fill_step:
                row = {'csv': os.path.basename(csv_path), 'log': os.path.basename(log_path),
                       'date': ts.strftime('%Y-%m-%d %H:%M'), 'step': k, 'text': text.strip(),
                       'valve': st['valve'], 'sp': st['sp'], 'pid': st['pid']}
                row.update(feat)
                yield row
            break


def update_history(root=HOME, rebuild=False):
    """Parses event logs not seen before and appends their steps to
    HISTORY_FILE. Returns the number of new rows."""
    seen = set()
    if not rebuild and os.path.exists(SEEN_FILE):
        with open(SEEN_FILE) as fh:
            seen = {line.strip() for line in fh if line.strip()}
    logs = sorted(glob.glob(os.path.join(root, "[0-9]" * 8, "*MiSA.log.txt")))
    csvs = sorted(glob.glob(os.path.join(root, "[0-9]" * 8, "*_exp*.txt")))
    csv_starts = sorted((s, c) for s, c in ((_csv_start(c), c) for c in csvs) if s)
    new_rows, new_seen = [], []
    for lp in logs:
        name = os.path.basename(lp)
        if name in seen:
            continue
        try:
            new_rows.extend(runs_from_log(lp, csv_starts))
        except Exception as e:  # one bad file shouldn't stop the rest
            print(f"  [skip] {name}: {e}")
        new_seen.append(name)
    write_header = rebuild or not os.path.exists(HISTORY_FILE)
    with open(HISTORY_FILE, 'w' if rebuild else 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        if write_header:
            w.writeheader()
        w.writerows(new_rows)
    with open(SEEN_FILE, 'w' if rebuild else 'a') as fh:
        fh.writelines(n + '\n' for n in new_seen)
    return len(new_rows)


def load_history():
    """Returns the cached rows (dicts with numeric fields as float)."""
    if not os.path.exists(HISTORY_FILE):
        return []
    out = []
    with open(HISTORY_FILE, newline='') as fh:
        for r in csv.DictReader(fh):
            for k in ['step', 'valve', 'sp'] + FEATURES + OCC_KEYS:
                r[k] = float(r[k]) if r.get(k) not in (None, '') else float('nan')
            out.append(r)
    return out


def select(history, valve, sp, exclude_csv=None):
    """Most recent RECENT_N past steps with this valve and setpoint."""
    rows = [r for r in history if int(r['valve']) == valve and r['sp'] == sp and r['csv'] != exclude_csv]
    return sorted(rows, key=lambda r: r['date'])[-RECENT_N:]


# ----------------------------------------------------------------------
# Comparing a new step with its history
# ----------------------------------------------------------------------
# metric: (direction, absolute floor, relative floor, unit format, meaning when abnormal)
#   direction 'both' / 'high' / 'low' = which side is abnormal
CHECKS = {
    'R':         ('both', 0.0,  0.25, "{:.3f}", "resistance"),
    'p_med':     ('both', 1.0,  0.25, "{:.1f} kPa", "settled pressure"),
    'cv':        ('high', 0.05, 0.0,  "{:.0%}", "flow CV"),
    'in_band':   ('low',  0.10, 0.0,  "{:.0%}", "time in band"),
    'arm_s':     ('high', 5.0,  0.0,  "{:.0f}s", "time to reach setpoint"),
    'overshoot': ('high', 0.20, 0.0,  "{:+.0%}", "overshoot"),
}


def compare(feat, past):
    """Returns (summary text, [abnormal descriptions]) for one step vs its
    past steps. Normal range = 5th-95th percentile of the past values,
    widened by half its width (or the metric's floor, whichever is larger)."""
    parts, bad = [], []
    for m, (direction, abs_floor, rel_floor, fmt, meaning) in CHECKS.items():
        x = feat.get(m)
        vals = np.array([r[m] for r in past], dtype=float)
        vals = vals[np.isfinite(vals)]
        if x is None or not np.isfinite(x) or len(vals) < MIN_HISTORY:
            continue
        lo, hi, med = np.percentile(vals, 5), np.percentile(vals, 95), np.median(vals)
        margin = max(0.5 * (hi - lo), abs_floor, rel_floor * abs(med))
        parts.append(f"{meaning} {fmt.format(x)} (usual {fmt.format(lo)}..{fmt.format(hi)})")
        if direction in ('both', 'high') and x > hi + margin:
            bad.append(f"{meaning} {fmt.format(x)} is above its usual {fmt.format(lo)}..{fmt.format(hi)}")
        elif direction in ('both', 'low') and x < lo - margin:
            bad.append(f"{meaning} {fmt.format(x)} is below its usual {fmt.format(lo)}..{fmt.format(hi)}")
    return "; ".join(parts), bad


def summary(history):
    lines = [f"{len(history)} past closed-loop steps in {HISTORY_FILE}"]
    keys = sorted({(int(r['valve']), r['sp']) for r in history})
    for v, sp in keys:
        rows = select(history, v, sp)
        def med(k):
            x = np.array([r[k] for r in rows], dtype=float)
            x = x[np.isfinite(x)]
            return np.median(x) if len(x) else float('nan')
        lines.append(f"  P{v:02d} @ {sp:g} uL/min: n={len(rows):3d}  R {med('R'):.3f}  p {med('p_med'):.1f} kPa  "
                     f"CV {med('cv'):.0%}  in-band {med('in_band'):.0%}  arm {med('arm_s'):.0f}s  "
                     f"overshoot {med('overshoot'):+.0%}  peak {med('p_peak'):.1f} kPa")
    return lines


if __name__ == '__main__':
    n = update_history(rebuild='--rebuild' in sys.argv)
    print(f"{n} new steps added")
    print("\n".join(summary(load_history())))
