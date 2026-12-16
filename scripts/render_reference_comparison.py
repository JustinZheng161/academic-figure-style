"""Render the checked-in synthetic reference and output on the same display scale."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/"examples"/"reference-style"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True,type=Path)
    o=parser.parse_args().output
    with TemporaryDirectory() as directory:
        d=Path(directory)
        subprocess.run([sys.executable,str(ROOT/"scripts"/"draw_grouped_bars.py"),"--style",
                        str(FIXTURE/"figure-style.json"),"--output-dir",str(d)],check=True)
        subprocess.run(["inkscape",str(FIXTURE/"reference.svg"),"-o",str(d/"ref.png"),"-w","600"],check=True)
        pair=Image.new("RGB",(1240,490),"white")
        draw=ImageDraw.Draw(pair)
        for i,(filename,title) in enumerate([("ref.png","Original style reference (synthetic)"),
                        ("Grouped-Bars-Ref14.png","Configured output (different synthetic data)")]):
            with Image.open(d/filename) as handle:
                panel=handle.convert("RGBA")
            panel.thumbnail((600,450))
            pair.paste(panel,(10+i*620,32),panel)
            draw.text((20+i*620,12),title,fill="#263238")
        draw.line((619,30,619,481),fill="#d7dbdf")
        o.parent.mkdir(exist_ok=True,parents=True)
        pair.save(o,optimize=True)


if __name__ == "__main__":
    main()
