#!/usr/bin/env python3
# Copyright (C) 2026 Ben Loftin
#
# Author: Ben Loftin
#
# This file is licensed under the GNU General Public License version 3.
# You may redistribute and/or modify it under the terms of the GPLv3.
#
# SPDX-License-Identifier: GPL-3.0-only

"""Compare SIM_Mass_Spring_Damper output against analytic free decay."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt


SIM_DIR = Path(__file__).resolve().parents[1]
DEFAULT_LOG = SIM_DIR / "RUN_Simple_Oscillator" / "log_osc.csv"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare mass-spring-damper CSV output to analytic free decay."
    )
    parser.add_argument(
        "log",
        nargs="?",
        type=Path,
        default=DEFAULT_LOG,
        help=f"Trick ASCII log to compare (default: {DEFAULT_LOG})",
    )
    parser.add_argument("--m", type=float, default=1.0, help="Mass in kg.")
    parser.add_argument("--c", type=float, default=1.0, help="Damping coefficient in N*s/m.")
    parser.add_argument("--k", type=float, default=25.0, help="Spring stiffness in N/m.")
    parser.add_argument("--x0", type=float, default=0.10, help="Initial position in m.")
    parser.add_argument("--v0", type=float, default=0.0, help="Initial velocity in m/s.")
    parser.add_argument(
        "--out",
        type=Path,
        help="Output plot path (default: <sim directory>/validation/free_decay/free_decay_compare.png).",
    )
    parser.add_argument(
        "--validation-dir",
        type=Path,
        help="Directory for validation.csv (default: <sim directory>/validation).",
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

    if not data["sys.exec.out.time"]:
        raise ValueError(f"{path} contains no data rows")

    return data


def analytic_constants(mass, damping, stiffness):
    if mass <= 0.0:
        raise ValueError("Mass must be positive")
    if stiffness < 0.0:
        raise ValueError("Spring stiffness cannot be negative")
    if damping < 0.0:
        raise ValueError("Damping coefficient cannot be negative")

    omega_n = math.sqrt(stiffness / mass) if stiffness > 0.0 else 0.0
    alpha = damping / (2.0 * mass)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass)) if stiffness > 0.0 else 0.0

    if omega_n == 0.0:
        damping_case = "no_spring"
        omega_d = 0.0
    elif zeta < 1.0:
        damping_case = "underdamped"
        omega_d = omega_n * math.sqrt(1.0 - zeta * zeta)
    elif math.isclose(zeta, 1.0, rel_tol=1.0e-12, abs_tol=1.0e-12):
        damping_case = "critical"
        omega_d = 0.0
    else:
        damping_case = "overdamped"
        omega_d = 0.0

    return {
        "omega_n_radps": omega_n,
        "alpha_1ps": alpha,
        "zeta": zeta,
        "omega_d_radps": omega_d,
        "damping_case": damping_case,
    }


def analytic_state(time, mass, damping, stiffness, x0, v0, constants):
    omega_n = constants["omega_n_radps"]
    alpha = constants["alpha_1ps"]
    zeta = constants["zeta"]

    x = []
    v = []
    a = []
    energy = []

    for t in time:
        if omega_n == 0.0:
            if damping == 0.0:
                xi = x0 + v0 * t
                vi = v0
            else:
                xi = x0 + (mass * v0 / damping) * (1.0 - math.exp(-damping * t / mass))
                vi = v0 * math.exp(-damping * t / mass)
        elif zeta < 1.0:
            omega_d = constants["omega_d_radps"]
            exp_term = math.exp(-alpha * t)
            cos_term = math.cos(omega_d * t)
            sin_term = math.sin(omega_d * t)
            coeff_a = x0
            coeff_b = (v0 + alpha * x0) / omega_d
            bracket = coeff_a * cos_term + coeff_b * sin_term
            bracket_dot = -coeff_a * omega_d * sin_term + coeff_b * omega_d * cos_term
            xi = exp_term * bracket
            vi = exp_term * (bracket_dot - alpha * bracket)
        elif math.isclose(zeta, 1.0, rel_tol=1.0e-12, abs_tol=1.0e-12):
            coeff_a = x0
            coeff_b = v0 + alpha * x0
            exp_term = math.exp(-alpha * t)
            xi = (coeff_a + coeff_b * t) * exp_term
            vi = (coeff_b - alpha * (coeff_a + coeff_b * t)) * exp_term
        else:
            root_term = math.sqrt(alpha * alpha - omega_n * omega_n)
            r1 = -alpha + root_term
            r2 = -alpha - root_term
            coeff_1 = (v0 - r2 * x0) / (r1 - r2)
            coeff_2 = x0 - coeff_1
            exp_1 = math.exp(r1 * t)
            exp_2 = math.exp(r2 * t)
            xi = coeff_1 * exp_1 + coeff_2 * exp_2
            vi = coeff_1 * r1 * exp_1 + coeff_2 * r2 * exp_2

        ai = -(damping * vi + stiffness * xi) / mass
        ei = 0.5 * mass * vi * vi + 0.5 * stiffness * xi * xi

        x.append(xi)
        v.append(vi)
        a.append(ai)
        energy.append(ei)

    return {
        "x_m": x,
        "v_mps": v,
        "a_mps2": a,
        "energy_j": energy,
    }


def error_metrics(sim, analytic):
    mapping = [
        ("x_m", "dyn.osc.x_m"),
        ("v_mps", "dyn.osc.v_mps"),
        ("a_mps2", "dyn.osc.a_mps2"),
        ("energy_j", "dyn.osc.energy_j"),
    ]
    metrics = {}
    for short_name, sim_name in mapping:
        errors = [s - a for s, a in zip(sim[sim_name], analytic[short_name])]
        metrics[f"{short_name}_max_abs_error"] = max(abs(value) for value in errors)
        metrics[f"{short_name}_rms_error"] = math.sqrt(
            sum(value * value for value in errors) / len(errors)
        )
    return metrics


def write_validation_csv(path, args, constants, metrics):
    rows = [
        ("mass", args.m, "kg", "Configured mass."),
        ("damping", args.c, "N*s/m", "Configured viscous damping coefficient."),
        ("stiffness", args.k, "N/m", "Configured spring stiffness."),
        ("x0", args.x0, "m", "Analytic initial position."),
        ("v0", args.v0, "m/s", "Analytic initial velocity."),
        ("omega_n", constants["omega_n_radps"], "rad/s", "sqrt(k / m)."),
        ("alpha", constants["alpha_1ps"], "1/s", "Exponential decay rate c / (2 m)."),
        ("zeta", constants["zeta"], "--", "c / (2 sqrt(k m))."),
        ("omega_d", constants["omega_d_radps"], "rad/s", "omega_n sqrt(1 - zeta^2), underdamped only."),
        ("damping_case", constants["damping_case"], "--", "Analytic solution branch."),
    ]
    rows.extend((name, value, "", "Simulation minus analytic error metric.") for name, value in metrics.items())

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["quantity", "value", "units", "description"])
        writer.writerows(rows)


def plot_compare(time, sim, analytic, output, show):
    fig, axes = plt.subplots(4, 1, figsize=(11, 12), sharex=True)
    plots = [
        ("dyn.osc.x_m", "x_m", "Position (m)"),
        ("dyn.osc.v_mps", "v_mps", "Velocity (m/s)"),
        ("dyn.osc.a_mps2", "a_mps2", "Acceleration (m/s^2)"),
        ("dyn.osc.energy_j", "energy_j", "Energy (J)"),
    ]

    for axis, (sim_name, analytic_name, label) in zip(axes, plots):
        axis.plot(time, sim[sim_name], label="Trick", linewidth=1.5)
        axis.plot(time, analytic[analytic_name], "--", label="Analytic", linewidth=1.3)
        axis.set_ylabel(label)
        axis.grid(True, alpha=0.3)

    axes[0].legend()
    axes[-1].set_xlabel("Simulation time (s)")
    fig.suptitle("Mass-Spring-Damper Free-Decay Validation")
    fig.tight_layout()

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150)
    print(f"Saved comparison plot to {output}")

    if show:
        plt.show()
    else:
        plt.close(fig)


def main():
    args = parse_args()
    log = args.log.resolve()
    if not log.is_file():
        raise SystemExit(f"Log file not found: {log}")

    validation_dir = (
        args.validation_dir.resolve()
        if args.validation_dir
        else SIM_DIR  / "validation"
    )
    output = (
        args.out.resolve()
        if args.out
        else validation_dir / "free_decay/free_decay_compare.png"
    )

    try:
        sim = read_log(log)
        time = sim["sys.exec.out.time"]
        constants = analytic_constants(args.m, args.c, args.k)
        analytic = analytic_state(time, args.m, args.c, args.k, args.x0, args.v0, constants)
        metrics = error_metrics(sim, analytic)
        write_validation_csv(validation_dir / "free_decay/validation_results.csv", args, constants, metrics)
        plot_compare(time, sim, analytic, output, args.show)
        print(f"Wrote validation summary to {validation_dir / 'free_decay/validation_results.csv'}")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not compare {log}: {error}") from error


if __name__ == "__main__":
    main()
