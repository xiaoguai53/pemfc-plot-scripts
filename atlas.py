"""Generate single-panel PEMFC figures from one CSV per sweep (see README)."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import json

import matplotlib.pyplot as plt
import numpy as np

from plotter import Curve, plot_single, save_single, stack_metrics, __version__


def read_sweep(path, area_cm2, cells):
    """Accept a single monotonic sweep, without silently sorting or deduplicating."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = ["current_A", "stack_voltage_V"]
        if any((reader.fieldnames or []).count(key) != 1 for key in required):
            raise ValueError(f"{path.name}: expected current_A and stack_voltage_V")
        values = []
        for row in reader:
            try:
                values.append([float(row[key]) for key in required])
            except (ValueError, TypeError) as exc:
                raise ValueError(f"{path.name}:{reader.line_num}: invalid number") from exc
    if len(values) < 2:
        raise ValueError(f"{path.name}: provide at least two points")
    result = stack_metrics(*zip(*values), area_cm2=area_cm2, cells=cells)
    delta = np.diff(result["current_A"])
    if not ((delta > 0).all() or (delta < 0).all()):
        raise ValueError(f"{path.name}: separate repeated currents and sweep directions")
    return result


def export_atlas(paths, output, *, area_cm2, cells, labels=None):
    """Write the plotted numbers and a manifest alongside all figures."""
    if labels is None:
        labels = [p.stem for p in paths]
    if not 1 <= len(paths) <= 4 or len(labels) != len(paths):
        raise ValueError("Use one to four files, one label per file")
    if len(set(labels)) != len(labels) or not all(label.strip() for label in labels):
        raise ValueError("Choose distinct, non-empty labels")
    runs = [read_sweep(p, area_cm2, cells) for p in paths]
    directions = [int(np.sign(run["current_A"][-1] - run["current_A"][0])) for run in runs]
    if len(set(directions)) > 1:
        raise ValueError("Only compare sweeps in the same direction")
    output.mkdir(parents=True, exist_ok=False)
    manifest = {"version": __version__, "cells": cells, "area_cm2_per_cell": area_cm2,
                "style": "gong2024", "inputs": [], "figures": []}
    xlabel = "Current density / A cm⁻²"

    def write(stem, curves, ylabel, **options):
        fig, _ = plot_single(curves, xlabel=xlabel, ylabel=ylabel, **options)
        try:
            manifest["figures"].extend(p.name for p in save_single(fig, output / stem))
        finally:
            plt.close(fig)

    for i, (path, label, run) in enumerate(zip(paths, labels, runs), 1):
        prefix = f"sweep_{i:02d}"
        manifest["inputs"].append(dict(file=path.name, label=label,
                                       sha256=sha256(path.read_bytes()).hexdigest(),
                                       table=prefix + ".csv"))
        with (output / (prefix + ".csv")).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(run.keys())
            writer.writerows(zip(*run.values()))
        j = run["current_density_A_cm2"]
        write(prefix, [Curve(j, run["stack_voltage_V"], "Stack voltage")],
              "Stack voltage / V", right=[Curve(j, run["power_W"], "Gross power")],
              right_ylabel="Gross power / W")

    if len(runs) > 1:
        for key, title in (("cell_voltage_V", "Mean cell voltage / V"),
                           ("power_density_W_cm2", "Gross power density / W cm⁻²")):
            write(key, [Curve(run["current_density_A_cm2"], run[key], label)
                        for run, label in zip(runs, labels)], title)
    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--area-cm2", type=float, required=True, help="active area per cell")
    parser.add_argument("--cells", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new directory")
    parser.add_argument("--labels", nargs="+", help="short comparison labels in input order")
    args = parser.parse_args()
    try:
        export_atlas(args.files, args.output, area_cm2=args.area_cm2,
                     cells=args.cells, labels=args.labels)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
