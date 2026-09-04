#!/usr/bin/env python3
"""Run the preserved model with labeled quick/full settings and saved outputs."""

from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time

os.environ["MPLBACKEND"] = "Agg"

import matplotlib
import numpy as np

import grace_state_vs_parametric as model


ROOT = Path(__file__).resolve().parent
NOISE_LEVELS = [0.01, 0.03, 0.05, 0.10]
QUICK = {"k_values": [0.2, 0.5, 2.0], "grid": 3, "scan_horizon": 50.0, "scan_dt": 0.05,
         "noise_runs": 4, "noise_horizon": 25.0, "noise_dt": 0.01}
FULL = {"k_values": [0.15, 0.20, 0.30, 0.40, 0.50, 0.80, 1.20, 2.00, 3.00],
        "grid": 9, "scan_horizon": 400.0, "scan_dt": 0.02,
        "noise_runs": 40, "noise_horizon": 300.0, "noise_dt": 0.01}
ARMS = [
    ("P1", "closed -> open, barrier candidate", [0.05, 0.05], model.K_ORIGINAL, "open"),
    ("P2", "closed -> open, closed candidate", [0.05, 0.05], model.K_CLOSED, "open"),
    ("P3", "open -> closed, unchanged field", [0.98, 0.98], model.K_ORIGINAL, "closed"),
    ("P4", "open -> closed, open candidate", [0.98, 0.98], model.K_OPEN, "closed"),
]


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, value):
        for stream in self.streams:
            stream.write(value)
            stream.flush()
        return len(value)

    def flush(self):
        for stream in self.streams:
            stream.flush()


def reserve_output(requested: Path | None, mode: str) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = requested or ROOT / "runs" / f"{mode}-{stamp}"
    path = path.expanduser().resolve()
    path.mkdir(parents=True, exist_ok=False)
    return path


def source_hash() -> str:
    return hashlib.sha256((ROOT / "grace_state_vs_parametric.py").read_bytes()).hexdigest()


def execute(mode: str, output: Path) -> dict:
    started = time.perf_counter()
    config = dict(QUICK if mode == "quick" else FULL)
    print(f"MODE: {mode.upper()}")
    if mode == "quick":
        print("Reduced workflow check. This does not run the original full statistical protocol.")
    else:
        print("Original scan, deterministic arms, stochastic settings, verdict, and figure.")
    print("Zero observed visits in a finite sample do not prove unreachability.")

    if mode == "full":
        print(model.__doc__)
        scan = [{"k": k, "original_regime_label": label}
                for k, label in model.scan_bifurcations(config["k_values"]).items()]
    else:
        print("\n[1] QUICK SCAN: sampled terminal labels")
        scan = []
        for k in config["k_values"]:
            labels = sorted(model.attractors_for_k(
                k, grid=config["grid"], t_end=config["scan_horizon"], dt=config["scan_dt"]
            ))
            scan.append({"k": k, "sampled_terminal_labels": labels})
            print(f"    k={k}: {labels}")

    deterministic = model.deterministic_arms()
    if mode == "full":
        rates = model.stochastic_tests()
        model.verdict(*rates)
    else:
        print("\n[3] QUICK NOISE TRIALS: any threshold visit within the stated horizon")
        rng = np.random.default_rng(model.RNG_SEED)
        rates = tuple(model.stochastic_test(
            f"{name}: {label}", np.array(initial), k, target, NOISE_LEVELS,
            config["noise_runs"], config["noise_horizon"], rng,
        ) for name, label, initial, k, target in ARMS)
        print("\nOriginal P1-P4 verdict not evaluated in quick mode.")

    rows = []
    for (name, label, initial, k, target), arm_rates in zip(ARMS, rates):
        for noise, rate in arm_rates.items():
            rows.append({
                "arm": name, "description": label, "k": k, "target": target,
                "noise": noise, "runs": config["noise_runs"],
                "horizon": config["noise_horizon"],
                "hits": int(round(float(rate) * config["noise_runs"])),
                "fraction": float(rate),
            })

    model.make_figure()
    model.plt.close("all")
    report = {
        "mode": mode,
        "scope": "Reduced workflow check" if mode == "quick" else "Original finite numerical protocol",
        "source_sha256": source_hash(),
        "seed": model.RNG_SEED,
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "matplotlib": matplotlib.__version__},
        "configuration": {**config, "noise_levels": NOISE_LEVELS,
            "deterministic_horizon": 100.0, "intervention_time": 25.0, "deterministic_dt": 0.01,
            "gamma": model.GAMMA, "hill_n": model.N_HILL, "beta": model.BETA,
            "delta": model.DELTA, "alpha": model.ALPHA,
            "open_threshold": model.OPEN_THRESHOLD, "closed_threshold": model.CLOSED_THRESHOLD},
        "basin_scan": scan,
        "deterministic_arms": {name: {"final_state": final.tolist(), "classification": model.classify(final)}
                               for name, final in deterministic.items()},
        "noise_trials": rows,
        "interpretation": "Threshold visits are finite-horizon observations. Deterministic attractors and stochastic reachability are different properties.",
        "full_original_protocol_executed": mode == "full",
        "elapsed_seconds": round(time.perf_counter() - started, 3),
    }
    (output / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with (output / "crossing_rates.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nFinished in {report['elapsed_seconds']:.3f} seconds. Results: {output}")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=["quick", "full"], default="quick")
    parser.add_argument("--output-dir", type=Path, help="Save into a NEW directory (existing paths are refused).")
    args = parser.parse_args()
    expected = json.loads((ROOT / "provenance/source_manifest.json").read_text(encoding="utf-8"))["sha256"]
    if source_hash() != expected:
        parser.error("Reference source differs from the preserved upload; record changes as a new version.")
    try:
        output = reserve_output(args.output_dir, args.mode)
    except OSError as exc:
        parser.error(f"Cannot create a new output directory: {exc}")
    previous = Path.cwd()
    try:
        with (output / "console.txt").open("w", encoding="utf-8") as log:
            with redirect_stdout(Tee(sys.stdout, log)), redirect_stderr(Tee(sys.stderr, log)):
                os.chdir(output)
                execute(args.mode, output)
    finally:
        os.chdir(previous)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
