"""Reviews a MiSA sequence file before a run and reports problems with the
file's line numbers. Mirrors the parsing in main.py (openSeqFile for the
header lines, read_seq_commands / SequenceControlTime for the steps), so a
step that passes here won't raise mid-run.

Each issue is (line_no, level, text, message), level 'error' (the run must
not start) or 'warning' (the run may start after the operator confirms).

Offline: python seq_review.py <seqfile>
"""
import sys

ERROR, WARNING = 'error', 'warning'
VALVE_MIN, VALVE_MAX = 1, 10        # ui.voltage / valve_state have 10 entries
MODES = {'u': 'flow rate (uL/min)', 'p': 'pressure', 'a': 'acquire', 'c': 'temperature'}
MAX_FIELDS = 6                      # valve, setpoint, stop, PID, watchdog, watchdog duration
TEMP_MAX = 1000                     # 'c' mode is in tenths of a degree: 1000 = 100.0 C
WATCHDOG_DEFAULT_S = 10             # main.STABILITY_SUSTAIN_S


def _is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def _header_kind(text):
    """Returns the header type openSeqFile would consume this line as
    ('report', 'kPa', 'AI8', 'slack'), or None if it is not a valid header."""
    if text == 'report':
        return 'report'
    letter, rest = text[:1], text[1:]
    if letter in ('a', 'l') and 'kPa' in text:
        value, _, dur = rest.partition(',')
        dur = dur.strip()
        if (value.endswith('kPa') and _is_number(value[:-3])
                and dur.endswith('s') and _is_number(dur[:-1])):
            return 'kPa'
    if letter in ('a', 'l') and 'AI8' in text:
        value, _, dur = rest.partition(',')
        value, dur = value.strip(), dur.strip()
        if (value.endswith('AI8') and _is_number(value[:-3])
                and (not dur or (dur.endswith('s') and _is_number(dur[:-1])))):
            return 'AI8'
    if text.startswith('U') and len(text) >= 9 and text.isalnum() and text.isupper():
        return 'slack'
    return None


def _header_hint(text):
    """Explains a line that looks like a header but isn't one, else None."""
    if text.lower() == 'report':
        return "write the report header as lowercase 'report'"
    if 'kpa' in text.lower():
        return "pressure limit header must be <a|l><kPa>kPa,<duration>s, e.g. 'a30kPa,60s'"
    if 'ai8' in text.lower():
        return "water sensor header must be <a|l><threshold>AI8[,<duration>s], e.g. 'a0AI8,300s'"
    return None


def _review_step(text):
    """Returns (issues, info) for one step line; issues are (level, message),
    info is a dict (valve, mode, setpoint, stop) for the cross-step checks,
    or None when the step can't be parsed."""
    issues = []
    fields = [f.strip() for f in text.split(',')]
    img = bool(fields) and fields[-1].lower() == 'img'
    if img:
        fields = fields[:-1]
    if len(fields) < 3:
        return [(ERROR, f"needs at least 3 fields '<valve>,<setpoint><mode>,<stop><s|u>', "
                        f"found {len(fields)}")], None
    if len(fields) > MAX_FIELDS:
        issues.append((ERROR, f"too many fields ({len(fields)}, max {MAX_FIELDS}) "
                              "-- missing line break between two steps?"))

    valve, setpoint, stop = fields[:3]
    info = {'img': img}
    if valve[:1] not in ('P', 'A') or not valve[1:].isdigit():
        issues.append((ERROR, f"valve '{valve}' must be P or A followed by a number, e.g. P01"))
    else:
        info['valve'] = int(valve[1:])
        if info['valve'] == 0:
            # open_single_valve(0) closes every valve: fine for a rest step only
            if _is_number(setpoint[:-1]) and float(setpoint[:-1]) != 0:
                issues.append((ERROR, f"valve '{valve}' selects no valve, so "
                                      f"'{setpoint}' can't flow"))
        elif not VALVE_MIN <= info['valve'] <= VALVE_MAX:
            issues.append((ERROR, f"valve '{valve}' is out of range "
                                  f"(P{VALVE_MIN:02d}-P{VALVE_MAX:02d})"))

    mode = setpoint[-1:]
    if mode not in MODES:
        issues.append((ERROR, f"setpoint '{setpoint}' must end with a mode letter "
                              f"({', '.join(MODES)})"))
    elif not _is_number(setpoint[:-1]):
        issues.append((ERROR, f"setpoint '{setpoint}' is not a number followed by '{mode}'"))
    else:
        info['mode'] = mode
        info['setpoint'] = float(setpoint[:-1])
        if info['setpoint'] < 0:
            issues.append((ERROR, f"setpoint '{setpoint}' is negative"))
        if mode == 'c' and info['setpoint'] > TEMP_MAX:
            issues.append((WARNING, f"temperature '{setpoint}' is in tenths of a degree "
                                    f"= {info['setpoint'] / 10:g} C"))

    unit = stop[-1:]
    if unit not in ('s', 'u'):
        issues.append((ERROR, f"stop condition '{stop}' must end with 's' (seconds) "
                              "or 'u' (uL)"))
    elif unit == 's' and not stop[:-1].isdigit():
        # read_seq_commands uses int() for seconds
        issues.append((ERROR, f"stop time '{stop}' must be a whole number of seconds"))
    elif unit == 'u' and not _is_number(stop[:-1]):
        issues.append((ERROR, f"stop volume '{stop}' is not a number followed by 'u'"))
    else:
        info['stop'] = (float(stop[:-1]), unit)
        if unit == 'u' and info.get('mode') == 'u' and info.get('setpoint') == 0:
            issues.append((ERROR, f"volume stop '{stop}' with 0 flow never completes "
                                  "-- use a time stop, e.g. '10s'"))
        elif unit == 'u' and info.get('mode') in ('a', 'c'):
            issues.append((WARNING, f"volume stop '{stop}' on a '{info['mode']}' step "
                                    "depends on flow that this step doesn't drive"))

    if len(fields) > 3:
        pid = fields[3].split(';')
        if len(pid) != 3 or not all(_is_number(p) for p in pid):
            hint = ''
            if fields[3][:1] in ('a', 'l') and fields[3].endswith('per'):
                hint = " -- the watchdog needs the PID field before it, e.g. '0.1;0.001;0.1,a50per'"
            elif any(c.isalpha() for c in fields[3]):
                # two steps merged: the remaining fields belong to the next step
                issues = [i for i in issues if 'too many fields' not in i[1]]
                issues.append((ERROR, f"PID '{fields[3]}' must be three numbers 'Kp;Ki;Kd' "
                                      "-- missing line break between two steps?"))
                return issues, None
            issues.append((ERROR, f"PID '{fields[3]}' must be three numbers 'Kp;Ki;Kd'{hint}"))
        else:
            info['pid'] = tuple(float(p) for p in pid)
            if any(g < 0 for g in info['pid']):
                issues.append((WARNING, f"PID '{fields[3]}' has a negative gain"))

    if len(fields) > 4 and fields[4]:
        spec = fields[4]
        if not (spec[:1] in ('a', 'l') and spec.endswith('per') and _is_number(spec[1:-3])):
            issues.append((ERROR, f"stability watchdog '{spec}' must be <a|l><tolerance>per, "
                                  "e.g. 'a50per'"))
        elif info.get('mode') not in (None, 'u'):
            issues.append((WARNING, f"stability watchdog '{spec}' only works on 'u' "
                                    "(flow rate) steps and is ignored here"))
        elif float(spec[1:-3]) <= 0:
            issues.append((ERROR, f"stability watchdog tolerance '{spec}' must be above 0"))
        else:
            info['watchdog'] = [spec[0], float(spec[1:-3]), WATCHDOG_DEFAULT_S]
    if len(fields) > 5 and fields[5]:
        dur = fields[5][:-1] if fields[5].endswith('s') else fields[5]
        if not _is_number(dur) or float(dur) <= 0:
            issues.append((ERROR, f"watchdog duration '{fields[5]}' must be seconds, e.g. '10s'"))
        elif 'watchdog' in info:
            info['watchdog'][2] = float(dur)

    if any(level == ERROR for level, _ in issues):
        return issues, None
    return issues, info


def _describe_header(kind, text):
    action = 'abort' if text[:1] == 'a' else 'log only'
    if kind == 'report':
        return "header: priming report at the end of the run"
    if kind == 'slack':
        return f"header: mention <@{text}> in the Slack thread"
    value, _, dur = text[1:].partition(',')
    dur = f"{float(dur.strip()[:-1]):g} s" if dur.strip() else "the default duration"
    if kind == 'kPa':
        return f"header: {action} if pressure > {float(value[:-3]):g} kPa for {dur}"
    return f"header: {action} if water sensor AI8 > {float(value.strip()[:-3]):g} for {dur}"


def _describe_step(info, pid_from):
    """One line of what the step will do; pid_from is the line number whose
    PID this step inherits (None = the PID last used before the run)."""
    mode, sp = info['mode'], info['setpoint']
    amount, unit = info['stop']
    stop = f"for {amount:g} s" if unit == 's' else f"until {amount:g} uL pumped"
    if unit == 'u' and mode == 'u' and sp > 0:
        stop += f" (~{amount / sp:.1f} min)"
    valve = f"P{info['valve']:02d}"
    if mode == 'u' and sp == 0:
        text = f"{valve}: rest, no flow, {stop}"
    elif mode == 'u':
        text = f"{valve}: flow {sp:g} uL/min {stop}"
    elif mode == 'p':
        text = f"{valve}: open-loop pressure {sp:g} {stop}"
    elif mode == 'a':
        text = f"{valve}: acquire images (MDA file), {stop}"
    else:
        text = f"{valve}: set temperature {sp / 10:g} C, {stop}"
    if mode == 'u' and sp > 0:
        if 'pid' in info:
            text += ", PID " + ";".join(f"{g:g}" for g in info['pid'])
        elif pid_from is not None:
            text += f", PID from line {pid_from}"
        else:
            text += ", PID last used (none set yet in this file)"
        if 'watchdog' in info:
            letter, tol, dur = info['watchdog']
            text += (f", {'abort' if letter == 'a' else 'log'} if flow is off by "
                     f">{tol:g}% for {dur:g} s")
    if info['img']:
        text += ", Slack screenshot at the end"
    return text


def review_all(lines, context=None):
    """lines: list of (line_no, text) in file order, headers included.
    context (optional, from the GUI): {'thermo_plate': bool, 'mda_file': bool}.
    Returns (records, issues): records = [(line_no, text, description)] for
    every non-blank line (description None if it can't be read), issues =
    [(line_no, level, text, message)]."""
    context = context or {}
    out = []
    records = []
    seen_headers = {}
    in_header = True
    steps = []
    pid_from = None
    for line_no, raw in lines:
        text = raw.strip()
        if not text:
            continue
        kind = _header_kind(text)
        if in_header and kind:
            if kind in seen_headers:
                out.append((line_no, WARNING, text,
                            f"repeats the '{kind}' header of line {seen_headers[kind]}; "
                            "this one wins"))
            seen_headers[kind] = line_no
            records.append((line_no, text, _describe_header(kind, text)))
            continue
        in_header = False
        if kind:
            out.append((line_no, ERROR, text,
                        "header line after the first step -- move it to the top of the file"))
            records.append((line_no, text, None))
            continue
        issues, info = _review_step(text)
        hint = _header_hint(text)
        if hint and any(level == ERROR for level, _ in issues):
            issues = [(ERROR, f"not a valid header or step: {hint}")]
        out.extend((line_no, level, text, msg) for level, msg in issues)
        if info is not None:
            steps.append((line_no, text, info))
            records.append((line_no, text, _describe_step(info, pid_from)))
            if 'pid' in info:
                pid_from = line_no
        else:
            records.append((line_no, text, None))

    if not steps and not any(level == ERROR for _, level, _, _ in out):
        out.append((None, ERROR, '', "no steps found in the sequence file"))
    modes = {info.get('mode') for _, _, info in steps}
    if 'c' in modes and context.get('thermo_plate') is False:
        n, t, _ = next(s for s in steps if s[2].get('mode') == 'c')
        out.append((n, WARNING, t, "temperature step but the ThermoPlate is disabled "
                                   "-- the step will do nothing"))
    if 'a' in modes and context.get('mda_file') is False:
        n, t, _ = next(s for s in steps if s[2].get('mode') == 'a')
        out.append((n, WARNING, t, "acquire step but no MDA file is loaded"))
    if steps:
        n, t, info = steps[-1]
        if info.get('mode') in ('u', 'p') and info.get('setpoint', 0) != 0:
            out.append((n, WARNING, t,
                        f"the last step leaves {info['setpoint']:g}{info['mode']} on; all valves "
                        "close at the end anyway, but an explicit closing step (e.g. "
                        "'P01,0u,10s') makes the intent clear"))
    out.sort(key=lambda i: (i[0] is None, i[0] or 0))
    return records, out


def review(lines, context=None):
    """Like review_all, returning only the issues."""
    return review_all(lines, context)[1]


def format_all(records, issues):
    """Every line with how it will be run, then OK or its problems."""
    by_line = {}
    for line_no, level, _, msg in issues:
        by_line.setdefault(line_no, []).append((level, msg))
    lines = []
    for line_no, text, desc in records:
        found = by_line.pop(line_no, [])
        status = ('ERROR' if any(l == ERROR for l, _ in found)
                  else 'WARNING' if found else 'OK')
        lines.append(f"Line {line_no} [{status}] {text}")
        if desc:
            lines.append(f"    = {desc}")
        lines.extend(f"    ! {level}: {msg}" for level, msg in found)
    for line_no, found in by_line.items():   # file-level issues, empty rows
        where = f"Line {line_no}" if line_no is not None else "File"
        lines.extend(f"{where} [{level.upper()}] {msg}" for level, msg in found)
    n_err = sum(1 for i in issues if i[1] == ERROR)
    n_warn = len(issues) - n_err
    lines.append(f"{len(records)} lines reviewed: {n_err} error(s), {n_warn} warning(s)")
    return "\n".join(lines)


def format_issues(issues):
    lines = []
    for line_no, level, text, msg in issues:
        where = f"Line {line_no}" if line_no is not None else "File"
        lines.append(f"{where} [{level}]: {msg}")
        if text:
            lines.append(f"    -> {text}")
    return "\n".join(lines)


def review_file(path, context=None):
    """Returns (records, issues) for a sequence file on disk."""
    with open(path, 'r') as f:
        return review_all(list(enumerate(f.read().splitlines(), 1)), context)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit("usage: python seq_review.py <seqfile>")
    records, issues = review_file(sys.argv[1])
    print(format_all(records, issues))
    sys.exit(1 if any(level == ERROR for _, level, _, _ in issues) else 0)
