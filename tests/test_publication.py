"""Synthetic values only. Run from project root with unittest discovery."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from atlas import export_atlas, read_sweep
from config import (apply_style, create_figure, get_color, get_figure_size,
                    get_preset, save_figure)
from plotter import (Curve, plot_polarization, plot_single, save_single,
                     stack_metrics)


class PublicationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.addCleanup(plt.close, "all")
        context = mpl.rc_context()
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        self.line = Curve([0, 1, 2], [5, 4, 3], "Voltage")
        self.options = dict(xlabel="Current / A", ylabel="Voltage / V")

    def test_preset(self):
        rc = get_preset("gong2024")
        self.assertEqual(get_figure_size("gong2024"), (6.4, 4.4))
        self.assertEqual(rc["savefig.dpi"], 600)
        self.assertEqual(rc["axes.linewidth"], 1.4)
        self.assertEqual(rc["lines.linewidth"], 2.2)
        self.assertEqual(rc["lines.markersize"], 8)
        self.assertEqual(get_color(5, "gong2024"), "#0571b0")
        self.assertTrue(rc["xtick.minor.visible"])
        self.assertEqual(rc["font.family"][0], "Times New Roman")

    def test_config_overrides_and_restore(self):
        before = mpl.rcParams.copy()
        prev = apply_style("gong2024", colors="science", figsize="wide", dpi=82)
        self.assertEqual(mpl.rcParams["figure.figsize"], [8, 4])
        self.assertEqual(mpl.rcParams["axes.prop_cycle"].by_key()["color"][0],
                         get_color(0, "science"))
        mpl.rcParams.update(prev)
        for key in prev:
            self.assertEqual(mpl.rcParams[key], before[key], key)

    def test_legacy(self):
        for preset in ("nature", "science", "minimal", "custom"):
            fig, _ = create_figure(preset)
            np.testing.assert_allclose(fig.get_size_inches(), [3.5, 2.8])
        fig, _ = plot_polarization(np.array([0, 1]), np.array([1., .5]))
        np.testing.assert_allclose(fig.axes[1].lines[0].get_ydata(), [0., .5])

    def test_config_export(self):
        fig, _ = create_figure("gong2024")
        save_figure(fig, str(self.folder / "config"), formats=("png",))
        self.check_png(self.folder / "config.png")

    def test_area_and_sign(self):
        values = stack_metrics([-2, 0, 8], [4, 5, 3], area_cm2=4, cells=5)
        np.testing.assert_allclose(values["power_W"], [-8, 0, 24])
        np.testing.assert_allclose(values["current_density_A_cm2"], [-.5, 0, 2])
        np.testing.assert_allclose(values["power_density_W_cm2"], [-.4, 0, 1.2])
        np.testing.assert_allclose(values["cell_voltage_V"], [.8, 1, .6])

    def test_invalid_stack(self):
        for area, cells in ((0, 1), (-1, 1), (np.nan, 1), (4, 0), (4, 2.5), (4, True)):
            with self.subTest(area=area, cells=cells), self.assertRaises(ValueError):
                stack_metrics([1], [2], area_cm2=area, cells=cells)

    def test_double_axis_and_style_isolation(self):
        apply_style("minimal")
        fig, ax = plot_single([self.line], right=[Curve([0, 1, 2], [0, 4, 6], "Power")],
                              right_ylabel="Power / W", **self.options)
        right = fig.axes[1]
        self.assertTrue(ax.spines["left"].get_visible())
        self.assertFalse(ax.spines["right"].get_visible())
        self.assertFalse(right.spines["top"].get_visible())
        self.assertTrue(right.spines["right"].get_visible())
        self.assertEqual(ax.lines[0].get_marker(), "o")
        self.assertEqual(right.lines[0].get_markerfacecolor(), "white")
        self.assertEqual(right.lines[0].get_marker(), "s")
        self.assertEqual(right.lines[0].get_linestyle(), "--")
        self.assertEqual(right.yaxis.label.get_color(), "#ca0020")
        self.assertEqual(len(ax.get_legend().get_texts()), 2)
        self.assertEqual(mpl.rcParams["axes.linewidth"], 0.8)
        self.assertEqual(ax.get_xticklabels()[0].get_fontweight(), "bold")

    def test_same_color_group_keeps_axis_color(self):
        fig, ax = plot_single([self.line, Curve([0, 1, 2], [3, 2, 1], "Minimum", "#0571b0")],
                              right=[Curve([0, 1, 2], [0, 1, 2], "Pressure")],
                              right_ylabel="Pressure / kPa", legend=None, **self.options)
        self.assertEqual(ax.yaxis.label.get_color(), "#0571b0")
        self.assertEqual(fig.axes[1].yaxis.label.get_color(), "#d95f02")

    def test_blocks_bad_data_and_clipping(self):
        for bad in (Curve([], [], "X"), Curve([1], [2, 3], "X"),
                    Curve([1], [np.nan], "X"), Curve([[1]], [[2]], "X")):
            with self.assertRaises(ValueError):
                plot_single([bad], **self.options)
        for extra in (dict(xlim=(0, 1)), dict(right=[self.line]),
                      dict(ylim=(3.1, 6)), dict(right_ylabel="Missing")):
            with self.assertRaises(ValueError):
                plot_single([self.line], **self.options, **extra)
        self.assertFalse(plt.get_fignums())

    def test_legend_checks_both_axes(self):
        with self.assertRaisesRegex(ValueError, "legend"):
            plot_single([self.line], right=[Curve([0, 1, 2], [0, 1, 2], "Power")],
                        right_ylabel="Power / W", legend="upper right", **self.options)

    def check_png(self, path):
        with Image.open(path) as im:
            self.assertEqual(im.size, (3840, 2640))
            self.assertAlmostEqual(im.info["dpi"][0], 600, places=2)
            im.verify()

    def test_formats_and_no_overwrite(self):
        fig, _ = plot_single([self.line], **self.options)
        stem = self.folder / "figure"
        png, svg = save_single(fig, stem)
        self.check_png(png)
        self.assertIn("<text", svg.read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            save_single(fig, stem, formats=("pdf", "svg"))
        self.assertFalse(stem.with_suffix(".pdf").exists())
        with self.assertRaises(ValueError):
            save_single(fig, stem, formats=("exe",))

    def csv_path(self, rows, name="test.csv"):
        path = self.folder / name
        path.write_text("current_A,stack_voltage_V\n" + rows, encoding="utf-8-sig")
        return path

    def test_no_mixing_or_sorting(self):
        for bad in ("", "1,5\n2,\n", "1,5\n2,nan", "1,5\n2,4\n1,3", "1,4\n1,4"):
            with self.assertRaises(ValueError):
                read_sweep(self.csv_path(bad), 1, 2)
        desc = read_sweep(self.csv_path("2,3\n1,4\n"), 1, 2)
        np.testing.assert_allclose(desc["current_A"], [2, 1])

    def test_opposite_directions(self):
        with self.assertRaisesRegex(ValueError, "same direction"):
            export_atlas([self.csv_path("1,4\n2,3"), self.csv_path("2,3\n1,4", "b.csv")],
                         self.folder / "out", cells=2, area_cm2=5)

    def test_atlas(self):
        inputs = [self.csv_path("0,4.8\n5,4\n10,3.6"),
                  self.csv_path("0,4.9\n5,4.2\n10,3.8", "b.csv")]
        out = self.folder / "out"
        metadata = export_atlas(inputs, out, cells=5, area_cm2=10)
        self.assertEqual(metadata, json.loads((out / "manifest.json").read_text("utf-8")))
        self.assertEqual(len(metadata["figures"]), 8)
        with (out / "sweep_01.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(float(rows[-1]["power_density_W_cm2"]), .72)
        with self.assertRaises(FileExistsError):
            export_atlas(inputs, out, cells=5, area_cm2=10)
