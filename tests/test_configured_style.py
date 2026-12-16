"""Test configured output artifacts, not only receipts."""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image
from test_examples import ROOT, run


def svg(text):
    return ET.fromstring(text)


def svg_length(text, property):
    return float(svg(text).get(property).removesuffix("pt"))


def svg_has_font(text, size, family):
    for element in svg(text).iter():
        if not element.tag.endswith("}text"):
            continue
        rules=dict(item.strip().split(":",1) for item in element.get("style","").split(";") if ":" in item)
        if rules.get("font-size","").strip()==f"{size:g}px" and family in rules.get("font-family",""):
            return True
        if re.search(rf"\b{size:g}px\b", rules.get("font","")) and family in rules["font"]:
            return True
    return False


class StyleTests(unittest.TestCase):
    def test_reference_to_grouped_bars_and_alternate_config(self):
        fixture = ROOT / "examples" / "reference-style"
        config = json.loads((fixture/"figure-style.json").read_text())
        ref = (fixture/"reference.svg").read_text()
        palette = config["palette"]["semantic_colors"]
        for color in palette.values():
            self.assertIn(color, ref)
        self.assertIn('width="110mm"',ref)
        self.assertIn('stroke-width="1.2"',ref)
        self.assertIn('stroke-width=".68"',ref)
        self.assertIn('font-family="DejaVu Serif"',ref)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            run("draw_grouped_bars.py","--style",fixture/"figure-style.json","--output-dir",root/"from-reference")
            base = root/"from-reference"/"Grouped-Bars-Ref14"
            text=base.with_suffix(".svg").read_text()
            self.assertAlmostEqual(svg_length(text,"width"),110*72/25.4,places=4)
            self.assertAlmostEqual(svg_length(text,"height"),82.5*72/25.4,places=4)
            self.assertTrue(svg_has_font(text,8,"DejaVu Serif"))
            self.assertTrue(svg_has_font(text,6.8,"DejaVu Serif"))
            self.assertRegex(text,r"stroke-width: 1\.2(?:[;\x22])")
            self.assertRegex(text,r"stroke-width: 0\.68(?:[;\x22])")
            pixels=np.array(Image.open(base.with_suffix(".png")).convert("RGB"))
            for token,color in config["palette"]["semantic_colors"].items():
                self.assertIn(color,text)
                if token.startswith("probe"):
                    rgb=tuple(bytes.fromhex(color[1:]))
                    self.assertGreater(np.all(pixels==rgb,axis=-1).sum(),400)
            pdf=base.with_suffix(".pdf").read_bytes()
            w,h=map(float,re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([0-9.]+)\s+([0-9.]+)",pdf).groups())
            self.assertAlmostEqual(w,110*72/25.4,places=4)
            self.assertAlmostEqual(h,82.5*72/25.4,places=4)
            self.assertIn(b"DejaVuSerif",pdf)
            config["canvas"].update(width_mm=94)
            config["strokes"].update(axis_pt=1.6,series_pt=.9)
            config["typography"].update(family="DejaVu Sans")
            config["palette"]["semantic_colors"]["probe_1"]="#521997"
            altered = root/"altered.json"
            altered.write_text(json.dumps(config))
            run("draw_grouped_bars.py","--style",altered,"--output-dir",root/"alternate")
            alternate=(root/"alternate"/base.name).with_suffix(".svg").read_text()
            self.assertAlmostEqual(svg_length(alternate,"width"),94*72/25.4,places=4)
            self.assertTrue(svg_has_font(alternate,8,"DejaVu Sans"))
            self.assertIn("#521997",alternate)
            self.assertNotIn("#247478",alternate)
            self.assertRegex(alternate,r"stroke-width: 1\.6(?:[;\x22])")
            self.assertRegex(alternate,r"stroke-width: 0\.9(?:[;\x22])")
            name="Grouped-Bars-Synthetic.csv"
            self.assertEqual((root/"from-reference"/name).read_bytes(),(root/"alternate"/name).read_bytes())

    def test_examples_consume_style_and_unchanged_data(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); cfg=root/"style.json"
            cfg.write_text(json.dumps({"canvas":{"width_mm":99},"typography":{"family":"DejaVu Sans Mono"},
                                       "strokes":{"axis_pt":1.4,"series_pt":1.65},
                                       "palette":{"semantic_colors":{"class_a":"#5a219a","class_b":"#bf7733"}}}))
            run("generate_chart_examples.py","--style",cfg,"--output-dir",root/"styled")
            run("generate_chart_examples.py","--output-dir",root/"default")
            s=(root/"styled"/"C08-Group-Colored-Trajectories.svg").read_text()
            for literal in ("#5a219a","#bf7733","stroke-width: 1.65","stroke-width: 1.4","DejaVu Sans Mono"):
                self.assertIn(literal,s)
            self.assertAlmostEqual(svg_length(s,"width"),99*72/25.4,places=4)
            for p in (root/"default").glob("*.csv"):
                self.assertEqual(p.read_bytes(),(root/"styled"/p.name).read_bytes(),p.name)

    def test_invalid_style_fails_before_writing(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for config, reason in [
                ({"palette":{"semantic_colors":{"probe_7":"#112233"}}}, "unknown executable field"),
                ({"palette":{"semantic_colors":{"probe_1":"red"}}}, "expected #RRGGBB"),
                ({"canvas":{"width_mm":0}}, "width_mm must be between"),
                ({"typography":{"family":"Nonexistent Typeface XQJPR 987"}}, "requested font is not installed"),
            ]:
                with self.subTest(config=config):
                    f=root/"invalid.json"; f.write_text(json.dumps(config))
                    with self.assertRaises(subprocess.CalledProcessError) as err:
                        run("draw_grouped_bars.py","--style",f,"--output-dir",root/"bad")
                    self.assertIn(reason,err.exception.stderr)
                    self.assertFalse((root/"bad").exists())
