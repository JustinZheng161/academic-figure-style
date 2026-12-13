"""Checks known synthetic output and visible-line detection through real command entry points."""
import collections
import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def run(name, *args):
    return subprocess.run(
        [sys.executable, str(ROOT/"scripts"/name), *map(str, args)],
        check=True, capture_output=True, text=True, timeout=90,
    )


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def numbers(rows, *names):
    return np.asarray([[float(row[name]) for name in names] for row in rows])


class RenderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="test-academic-figure-")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def test_charts_reproduce_nine_figures_and_known_data(self):
        run("generate_chart_examples.py","--output-dir",self.path)
        run("draw_grouped_bars.py","--output-dir",self.path)
        for suffix in ("svg","pdf","png"):
            self.assertEqual(len(list(self.path.glob(f"*.{suffix}"))),9)
        self.assertEqual(len(list(self.path.glob("*.csv"))),11)
        ternary = csv_rows(self.path/"C02-Ternary-Scatter.csv")
        self.assertEqual(len(ternary),39)
        proportions = numbers(ternary,"component_1_fraction","component_2_fraction","component_3_fraction")
        self.assertGreaterEqual(proportions.min(),0)
        np.testing.assert_allclose(proportions.sum(axis=1),1)
        corr = csv_rows(self.path/"C03-Annotated-Correlation.csv")
        mat = csv_rows(self.path/"C03-Annotated-Correlation-Matrix.csv")
        columns = [f"M0{i}" for i in range(1,7)]
        np.testing.assert_allclose(np.corrcoef(numbers(corr,*columns),rowvar=False),
                                   numbers(mat,*columns),atol=1e-13)
        cloud = numbers(csv_rows(self.path/"C06-Binned-Count-Heatmap.csv"),
                        "program_a_score","program_b_score")
        grid = numbers(csv_rows(self.path/"C06-Binned-Count-Heatmap-Bins.csv"),"count")
        expected = np.histogram2d(*cloud.T,bins=(30,30),range=((2,8),(2,8.7)))[0]
        np.testing.assert_array_equal(grid.reshape((30,30)),expected)
        self.assertEqual((int(expected.sum()),len(cloud)),(1199,1200))
        self.assertEqual((self.path/"C07-KDE-Contour-Density.csv").read_bytes(),
                         (self.path/"C06-Binned-Count-Heatmap.csv").read_bytes())
        self.assertIn("1,199/1,200 points shown",(self.path/"C06-Binned-Count-Heatmap.svg").read_text())
        self.assertIn("bandwidth factor 0.26",(self.path/"C07-KDE-Contour-Density.svg").read_text())
        trajectories = csv_rows(self.path/"C08-Group-Colored-Trajectories.csv")
        self.assertEqual(len(trajectories),64)
        seq = collections.defaultdict(list)
        for row in trajectories:
            seq[(row["class"], row["replicate"])].append(int(row["step"]))
        self.assertEqual(len(seq),8)
        self.assertTrue(all(steps==list(range(1,9)) for steps in seq.values()))
        bars = csv_rows(self.path/"Grouped-Bars-Synthetic.csv")
        self.assertEqual(len(bars),120)
        self.assertEqual(set(collections.Counter((r["variant"],r["probe"]) for r in bars).values()),{6})

    @unittest.skipUnless(shutil.which("inkscape"),"requires Inkscape CLI")
    def test_style_and_inherited_strokes_detect_overlap_without_false_fill(self):
        source = self.path/"panel.svg"
        dest = self.path/"sub"/"overlay.png"
        svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="120" viewBox="0 0 200 120">
          <style>.class-stroke { stroke-width: 5; stroke: #171717; }</style>
          <rect x="0" y="0" width="200" height="120" style="fill:white;stroke:none"/>
          <g transform="translate(12,4)">
             <text x="10" y="50" font-family="DejaVu Sans" font-size="30">Axis</text>
             {fixture}
          </g>
        </svg>'''
        rules = {
            "styled": '<path class="class-stroke" d="M 10 40 H 85"/>',
            "inherited": '<g style="stroke:black;stroke-width:5"><path d="M 10 40 H 85"/></g>',
            "clear": '<path class="class-stroke" d="M 10 70 H 85"/>',
        }
        for name, fixture in rules.items():
            with self.subTest(fixture=name):
                source.write_text(svg.replace("{fixture}",fixture), encoding="utf-8")
                reply = run("line_text_audit.py",source,dest,"--width",800).stdout
                apparent = re.search(r"overlap=(\d+), text=(\d+), stroke=(\d+)",reply)
                contacts,text,stroke = map(int, apparent.groups())
                self.assertGreater(text,0)
                self.assertGreater(stroke,0)
                self.assertEqual(contacts > 0, name != "clear")
                with Image.open(dest) as image:
                    self.assertEqual(image.size,(800,480))
                    pixels = np.asarray(image.convert("RGB"))
                    red = np.count_nonzero(np.all(pixels==[230,20,40],axis=-1))
                    self.assertEqual(red,contacts)
                self.assertEqual(list(dest.parent.iterdir()),[dest])

    @unittest.skipUnless(shutil.which("inkscape"),"requires Inkscape CLI")
    def test_empty_visible_text_is_inconclusive(self):
        source, dest = self.path/"outline.svg", self.path/"outline.png"
        source.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="120"><path d="M 5 10 H 120" stroke="black"/></svg>')
        reply = run("line_text_audit.py",source,dest,"--width",360).stdout
        self.assertIn("text=0",reply)
        self.assertIn("Inconclusive",reply)


if __name__ == "__main__":
    unittest.main()
