# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MiSA (Microfluidic Sequence Automation) is a PyQt5 GUI application for controlling an automated microfluidic system. It communicates with an Arduino via serial (pySerial) to perform pressure-based feedback control of fluid flow, and can integrate with a selector valve (IDEX MXsII), ThermoPlate (Modbus RTU), and a fluorescence microscope (pycromanager/Micro-Manager).

## Environment Setup

Install via conda using the provided environment file:
```
conda env create -f requirement.yml
conda activate MiSAenv
```

Key dependencies: Python 3.12, PyQt5, numpy, matplotlib, pyserial, pymodbus, pycromanager.

## Running the Application

```
python main.py
```

The UI file (`droplet_gui.ui`) is compiled to `droplet_gui.py` using PyQt5's `pyuic5`:
```
pyuic5 -o droplet_gui.py droplet_gui.ui
```
**Do not manually edit `droplet_gui.py`** — it is auto-generated from `droplet_gui.ui`.

## Hardware Configuration

Hardware flags are set in `config.py`. COM ports differ between PCs, so they are read from `ports.txt` (`KEY=value` per line, next to `config.py`; `_load_ports`), which is gitignored; missing file/keys fall back to the defaults in `_load_ports`. Don't hard-code a PC's ports in `config.py`.
- `ARDUINO_PORT` — Arduino Micro (9600 baud, never change baud rate)
- `SELECT_VALVE_PORT` — IDEX MXsII selector valve (19200 baud, serial)
- `THERMO_PLATE_PORT` — ThermoPlate via Modbus RTU (9600 baud)
- `THERMO_PLATE`, `FLOW_SENSOR`, `SELECT_VALVE` — booleans to enable/disable peripherals
- `REG_TYPE` — pressure regulator type (0=ITV0010, 1=ITV0030, 2=ITV0090, 3=EVL1050)
- `SLACK_WEBHOOK_URL` / `SLACK_BOT_TOKEN` / `SLACK_CHANNEL` — read from `slack.txt` (`KEY=value` per line, next to `config.py`; `_load_slack_config`), which is gitignored and kept out of this public repo. Missing file/keys default to `''` (disabled). `log_message()` calls `_notify_slack()` for every line, so Slack mirrors the on-screen log and the text log file 1:1 -- valve toggles, step start/complete, aborts, everything -- threaded into one message-per-run when a bot token + channel are set (`_start_slack_thread`, called at the top of `RunSequence()`), else falls back to plain (unthreaded) webhook posts.

## Architecture

### Module Roles

- **`main.py`** — Main entry point. `MainWindow(QMainWindow)` contains all application logic: sequence execution, PID feedback loop, data recording, real-time plotting, and hardware event handling. The GUI timer fires every 30 ms to call `update_figure()`, which polls Arduino, updates plots, and drives the sequence state machine.
- **`droplet_gui.py`** — Auto-generated PyQt5 UI class (`Ui_Droplet_formation`). Do not edit directly.
- **`ArduinoDAQ.py`** — Low-level Arduino serial protocol. All methods are static-style on the `AI` class. Sends ASCII command strings to the Arduino (e.g., `AI6,7\n`, `DO0H\n`, `FB9,200,0.16,0.022,0.1\n`). Opens `serial.Serial` at module import time — requires Arduino to be connected on startup.
- **`config.py`** — Single `config` class with hardware port/flag settings. Imported by `ArduinoDAQ.py`, `MXsII.py`, and `ThermoPlate.py` at module load.
- **`MXsII.py`** — Controls the IDEX MXsII 10-position selector valve over serial. `MXsIIt.FTWrite(message)` opens/writes/closes the serial port on each call (not persistent).
- **`ThermoPlate.py`** — Modbus RTU client wrapping `pymodbus` to control the ThermoPlate heater. `settemp(tmp)` and `readtemp()` open/close the connection per call. Temperature values are in tenths of a degree (e.g., 400 = 40.0°C).
- **`pycromanager_pipe.py`** — `acq_pycromanager` class that reads Micro-Manager MDA settings (JSON) and position files (.pos) and runs acquisitions via pycromanager. Used when a sequence step contains the `a` mode (acquire).
- **`matplotlibwidget.py`** — `MatplotlibWidget(FigureCanvasQTAgg)` with three subplots for real-time pressure, flow rate, and cumulative volume.

### Sequence File Format

Sequence files (in `seqfiles/`) are plain text, one command per line, optionally preceded by header lines. Blank lines are skipped.

```
<valve>,<value><mode>,<stop><unit>[,<Kp>;<Ki>;<Kd>[,<a|l><tolerance>per[,<duration>s]]][,img]
```

- `<valve>`: `P` plus a two-digit **decimal** position, `P01`-`P10` (parsed as `int(valve[1:])` in `read_seq_commands`; converted to hex only when addressing the MXsII selector valve, `f"P{valve_num:02X}"`). The prefix letter itself is not interpreted, but a step token must start with an uppercase letter so header lines can be told apart.
- `<mode>`: `u` = uL/min flow rate (closed-loop PID), `p` = raw Pa pressure (open loop), `a` = acquire images, `c` = Celsius (x10 for ThermoPlate). Acquisition is selected by the mode letter (`P02,0a,0s`), not by the valve prefix.
- `<unit>`: `s` = seconds (time-based stop), `u` = uL (volume-based stop)
- PID parameters are optional; once given they persist in `ui.last_pid` for later steps until another line changes them. Initial values are (0.1, 0.001, 0.1).
- Stability watchdog (optional, `u` mode only, requires the PID field to be present): `<a|l><tolerance>per[,<duration>s]`, e.g. `a50per,10s`. `a` aborts the sequence (via `abort_program()` + a blocking `QMessageBox`); `l` only logs a warning (`_flag_instability`, dedup'd so it won't spam). `_check_flow_stability` flags a step when the flow has been outside the +/-`tolerance`% band for at least `STABILITY_OCCUPANCY` (0.7) of the trailing `duration`-second window (default `STABILITY_SUSTAIN_S`, 10s) - not necessarily continuously. The watchdog only arms once flow first enters the tolerance band - so a dry line filling up doesn't trip it - within `STABILITY_ARM_TIMEOUT_S` (120s) of opening the valve, else it flags as if unstable (blocked/empty line). Omitting the field disables the watchdog for that step (default; all pre-existing sequence files are unaffected).
- `img` (optional, always the last field, after PID and the watchdog): sets `ui.send_step_image`, which uploads a window screenshot to the run's Slack thread when the step completes. Off by default.

**Header lines** (all optional) sit before the first step and may appear **in any order**; `openSeqFile` consumes each one and stops at the first line that matches none of them, so they never appear as steps:

- `<a|l><kPa value>kPa,<duration>s`, e.g. `a30kPa,60s` - sequence-wide pressure ceiling, checked every tick in `_check_pressure_limit` regardless of which step/mode is active: aborts (or logs) if channel-1 pressure (`valveLcd_1`, the channel the sequence engine drives) stays above the threshold for a continuous 60s. Protects the sample from prolonged high-pressure exposure.
- `<a|l><value>AI8,<duration>s`, e.g. `a2.5AI8,30s` - same thing for the water sensor on analog input 8 (`conf.WaterSensorCh`, only sampled when `conf.WATER_SENSOR` is set), checked in `_check_ai8_limit`. The current reading is also shown in the window title.
- A bare Slack user ID (all-uppercase alphanumeric, >= 9 chars, starting with `U`, no comma), e.g. `U06SFM9T6R3` - stored in `ui.slack_mention_user_id` and mentioned in the thread's first message (see `_start_slack_thread`).

Headers are distinguishable from steps because valve tokens always start with an uppercase `P`/`A` and contain a comma.

**Review at load** (`seq_review.py`): at the end of `openSeqFile`, `_show_sequence_review()` runs `seq_review.review_all()` on the loaded header lines + table rows, labelled with the file's line numbers (`ui.seq_header_lines`, `ui.seq_row_lines`; table row numbers if rows were added/removed). It mirrors `openSeqFile`'s header parsing and `read_seq_commands`' step parsing. Every line is printed to the on-screen log with how it will be run (`format_all`) and OK/its problems, and a dialog lists the errors (malformed field, merged steps, header after the first step, valve out of P01–P10, volume stop with 0 flow, ...) and warnings (no closing step, ThermoPlate step with the ThermoPlate off, acquire step without an MDA file). Printed, not `log_message`, so it doesn't go to the previous run's log/Slack thread; `RunSequence` writes the review text (`ui.seq_review_text`) into the new run's log file only (one Slack post per line would hit the rate limit). At Run, `_validate_sequence()` silently re-reviews the table and refuses to start on errors. Offline: `python seq_review.py <seqfile>`. As a last resort, a step that still fails to parse mid-run aborts the sequence rather than raising on every timer tick.

### Sequence State Machine

`SequenceControlTime()` is called from the 30 ms timer when `ui.number_of_commands != 0`. It tracks `ui.command` (current step index) and `ui.residualtime`/volume to decide when to advance. On step transition: closes all valves, optionally moves the selector valve, sets PID parameters, applies pressure, then opens the target valve.

### Data Recording

When recording is active (`ui.save = True`), the file starts with a header row and each timer tick appends a CSV row: `time_s, pressure_ch<k>_kPa (one per AI_CHANNELS entry), flow_rate, volume_uL, temperature, valve_num, water_sensor_AI8, step, target_flow` (`ui.last_ai8`, raw; -1 if no reading yet; `step` = 1-based sequence step, 0 outside a sequence; `target_flow` = 'u'-mode setpoint, else 0).

**Priming report** (`priming_report.py`): a `report` header line in the sequence file makes `_post_priming_report()` analyze the run's exp CSV at sequence end or abort, and post the result to the log/Slack (report-only, never aborts). For each 'u' step it reports flow stability (CV, in-band fraction) and hydraulic resistance R = (P - P0)/Q, and warns on no flow, unstable flow, R drifting within a step, or a valve whose R is >2x / <0.5x the median across valves. Valves are compared only within groups sharing the same PID field (= reservoir type: big bottles P01–P03/P10 vs small tubes P04–P09). It ends with SUGGESTED TOLERANCES per PID group × setpoint, learned from normal test steps (each valve's first active step = fill is skipped): flow watchdog `<tol>per,<dur>s` found by replaying `_check_flow_stability`'s arm + occupancy logic on the recorded flow (`WATCHDOG_OCCUPANCY` must match `STABILITY_OCCUPANCY`), pressure `<kPa>kPa,<dur>s` (1.5x settled pressure; duration = 2x the longest normal overshoot above it), and one sequence-wide pressure header. Also runnable offline: `python priming_report.py <csv>` (no step texts → all valves one group).

**History** (`flow_history.py`): learns normal behaviour from past runs in `~/YYYYMMDD/` by pairing each event log with its exp CSV — the CSV is split into steps at the >0.8 s gap every step change leaves (`time.sleep(1)` in `SequenceControlTime`), and each logged 'u' step is matched to a segment with the same valve, start within the logged minute, and matching duration/pumped volume. Per-step features (`step_features`: R, settled pressure, CV, in-band, time to setpoint, overshoot, peak, watchdog occupancy grid) are cached in `~/MiSA_history.csv` (+ `~/MiSA_history_seen.txt`), updated incrementally each time a report runs; `python flow_history.py [--rebuild]` rebuilds and prints a per-valve summary. Handles the old header-less CSV layouts (7 cols t,p1,p2,f,q,temp,valve until Sep 4 2026; 6 cols t,p1,f,q,temp,valve from Sep 11 2026). The report judges each test step against the last 50 past steps of the same valve & setpoint (5–95th pct, widened), lets that supersede the within-run cross-valve R comparison, and pools history into the tolerance suggestions. Runs with the log line "Priming report enabled for this run" (written by `RunSequence`) keep each valve's first (fill) step out of the history. Needs the `step`/`target_flow` columns. Example sequence: `seqfiles/priming_check.txt` (per valve: fill 30 µL/min ×50 µL, then 30 and 100 µL/min ×60 s each started from rest; log-only stability watchdogs; aborts only on the extreme `a60kPa,60s` pressure ceiling or the water sensor).

The water sensor (AI8) watchdog is on by default during every sequence: abort if the raw reading stays above `conf.WATER_SENSOR_THRESHOLD` (0) for more than `conf.WATER_SENSOR_ABORT_S` (300s) (`_set_default_ai8_limit`, `_check_ai8_limit`). An `<a|l><threshold>AI8[,<duration>s]` header line in the sequence file overrides it (e.g. `a50AI8` = abort if >50 for the default 300s; `l50AI8,60s` = log only after 60s). Like the kPa header, it must come before the first step and can be combined with the other header lines in any order. Files are saved to `~/YYYYMMDD/YYYYMMDD_HHMMSSNNNN.csv` via `ArduinoDAQ.AI.DefFile()`.

### Event Log File

`log_message()` prints to the on-screen log (via `_StdoutRedirect`), mirrors every line to a text file (`_write_log_file`), and posts every line to Slack (`_notify_slack`). A fresh log file is created each time `RunSequence()` starts (`_new_log_filepath`): `<same folder as the current exp CSV, i.e. os.path.dirname(ui.Filename)>\YYYYMMDDHHMMMiSA.log.txt`. If recording hasn't been started yet (`ui.Filename` still the `' '` placeholder) or that folder can't be written to, it falls back to `ui.Foldername` and logs a warning. `ui.log_filepath` stays pointed at that run's file until the next `RunSequence()` call.

### Pressure Conversion

Raw Arduino analog values are converted to kPa using regulator-specific coefficients in `update_figure()`:
```python
g = [0.1208, 1.097, -0.1208]
h = [-23.75, -223.75, 23.78]
c[i] = g[ui.reg] * c[i] + h[ui.reg]
```
`ui.reg` maps to `REG_TYPE` from `config.py` (0=ITV0010, 1=ITV0050, 2=ITV0090).
