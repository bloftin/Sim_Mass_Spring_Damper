#!/usr/bin/env python3
# Copyright (C) 2026 Ben Loftin
#
# Author: Ben Loftin
#
# This file is licensed under the GNU General Public License version 3.
# You may redistribute and/or modify it under the terms of the GPLv3.
#
# SPDX-License-Identifier: GPL-3.0-only

"""Plot state history from SIM_Mass_Spring_Damper Trick ASCII output."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


SIM_DIR = Path(__file__).resolve().parents[1]
DEFAULT_LOG = SIM_DIR / "RUN_Simple_Oscillator" / "log_osc.csv"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Plot position, velocity, and acceleration from log_osc.csv."
    )
    parser.add_argument(
        "log",
        nargs="?",
        type=Path,
        default=DEFAULT_LOG,
        help=f"Trick ASCII log to plot (default: {DEFAULT_LOG})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output image path (default: <log directory>/oscillator_states.png)",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Open an interactive plot window after saving the image.",
    )
    return parser.parse_args()


def name_without_units(name):
    return name.split(" {", 1)[0].strip()


def read_log(path):
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError(f"{path} does not contain a CSV header")

        columns = {name_without_units(name): name for name in reader.fieldnames}
        required = [
            "sys.exec.out.time",
            "dyn.osc.x_m",
            "dyn.osc.v_mps",
            "dyn.osc.a_mps2",
            "dyn.osc.force_n",
            "dyn.osc.energy_j",
            "dyn.osc.omega_n_radps",
            "dyn.osc.zeta",
            "dyn.osc.omega_d_radps",
        ]
        missing = [name for name in required if name not in columns]
        if missing:
            raise ValueError(
                "Missing required columns: "
                + ", ".join(missing)
                + ". Add them to the DRAscii recording group."
            )

        data = {name: [] for name in required}

        for row in reader:
            for name in required:
                data[name].append(float(row[columns[name]]))

    return data



def plot_states(data, output, show):
    time = data["sys.exec.out.time"]

    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    states = [
        ("dyn.osc.x_m", "x_m (m)"),
        ("dyn.osc.v_mps", "v_mps (m/s)"),
        ("dyn.osc.a_mps2", "a_mps2 (m/s^2)"),
    ]

    for axis, (name, label) in zip(axes, states):
        axis.plot(time, data[name], linewidth=1.5)
        axis.set_ylabel(label)
        axis.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Simulation time (s)")
    fig.suptitle("SIM_Mass_Spring_Damper State History")
    fig.tight_layout()

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150)
    print(f"Saved plot to {output}")

    if show:
        plt.show()
    else:
        plt.close(fig)


def main():
    args = parse_args()
    log = args.log.resolve()
    output = (
        args.output.resolve()
        if args.output
        else log.parent / "oscillator.png"
    )

    if not log.is_file():
        raise SystemExit(
            f"Log file not found: {log}\n"
            "Run SIM_Mass_Spring_Damper with the oscillator DRAscii recording group first."
        )

    try:
        data = read_log(log)
        plot_states(data, output, args.show)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not plot {log}: {error}") from error


if __name__ == "__main__":
    main()
