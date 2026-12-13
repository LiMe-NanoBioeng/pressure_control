#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Oct 14 17:41:01 2025

@author: eeprotocol(:K2)
"""

import os


def _load_local_file(filename, defaults):
    """Reads KEY=value lines from a per-PC file next to this one that is
    kept out of git via .gitignore. Only keys in defaults are read; a
    missing file, key or value keeps its default."""
    values = dict(defaults)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    try:
        with open(path, "r", encoding="utf-8-sig") as f:  # -sig: Notepad may add a BOM
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                if key in values and value.strip():
                    values[key] = value.strip()
    except OSError:
        pass
    return values


def _load_slack_config():
    """Reads SLACK_WEBHOOK_URL / SLACK_BOT_TOKEN / SLACK_CHANNEL from
    slack.txt. Kept out of config.py since this repo is public."""
    return _load_local_file("slack.txt", {
        "SLACK_WEBHOOK_URL": "", "SLACK_BOT_TOKEN": "", "SLACK_CHANNEL": ""})


def _load_ports():
    """COM ports differ between PCs: set them in ports.txt (e.g.
    ARDUINO_PORT=COM9), not here. These defaults apply to missing keys."""
    return _load_local_file("ports.txt", {
        "ARDUINO_PORT": "COM3", "THERMO_PLATE_PORT": "COM6", "SELECT_VALVE_PORT": "COM7"})


class config:
    def __init__(self):
        # COM ports: set per PC in ports.txt (see _load_ports above)
        ports = _load_ports()

        # Arduino
        self.ARDUINO_PORT=ports["ARDUINO_PORT"]
        
        # Thermo plate
        self.THERMO_PLATE=True
        self.THERMO_PLATE_PORT=ports["THERMO_PLATE_PORT"]
        
        # Flow sensor
        self.FLOW_SENSOR=True
        
        # Selector valve
        self.SELECT_VALVE=True
        self.SELECT_VALVE_PORT=ports["SELECT_VALVE_PORT"]
        
        # Analog input channels for pressure readings (sent as AI<ch1>,<ch2>,... to Arduino)
        self.AI_CHANNELS = (6,)
        # Water sensor: set WATER_SENSOR=True to enable monitoring on WaterSensorCh
        self.WATER_SENSOR = True
        self.WaterSensorCh = 8
        # Default water-sensor watchdog, active during every sequence unless the
        # sequence file overrides it with an '<a|l><value>AI8,<duration>s' header:
        # abort if the raw reading stays above WATER_SENSOR_THRESHOLD for more
        # than WATER_SENSOR_ABORT_S seconds. Set WATER_SENSOR_ABORT_S=None to disable.
        self.WATER_SENSOR_THRESHOLD = 0
        self.WATER_SENSOR_ABORT_S = 300

        # Pressure regulator type (you can also change it in GUI)
        # 0=ITV0010
        # 1=ITV0030
        # 2=ITV0090
        # 3=EVL1050
        self.REG_TYPE=0

        # Name shown in the Slack thread header ("YYYYMMDDHHMM <seqfile> at <name>")
        self.INSTRUMENT_NAME = "Nikon-TiE"

        # Slack notification settings, read from slack.txt (see
        # _load_slack_config above). Leave unset/blank to disable.
        #   SLACK_BOT_TOKEN + SLACK_CHANNEL -> threaded posts via chat.postMessage
        #     (one thread per RunSequence() call; every log_message() line
        #     replies into it). Preferred when both are set.
        #   SLACK_WEBHOOK_URL -> plain (non-threaded) posts, used as a fallback
        #     when no bot token/channel is configured.
        slack = _load_slack_config()
        self.SLACK_WEBHOOK_URL = slack["SLACK_WEBHOOK_URL"]
        self.SLACK_BOT_TOKEN = slack["SLACK_BOT_TOKEN"]
        self.SLACK_CHANNEL = slack["SLACK_CHANNEL"]
        
        
        
        
        
        