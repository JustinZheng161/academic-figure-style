"""Render candidate visible stroke/text contacts. This is not a clean-layout certificate."""
import argparse
import copy
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from lxml import etree
from PIL import Image


STROKES = {"path", "line", "polyline", "polygon", "rect", "circle", "ellipse"}
CONTAINERS = {"svg", "g", "a", "switch", "style", "title", "desc"}
DEFINITIONS = {"defs", "clipPath", "mask", "marker", "pattern", "filter",
               "linearGradient", "radialGradient", "symbol"}


def _tag(node):
    return etree.QName(node).localname if isinstance(node.tag, str) else ""


def _override_style(node, declaration):
    previous = (node.get("style") or "").rstrip("; ")
    node.set("style", previous + ";" + declaration if previous else declaration)


def trim(source, mode, dest):
    root = copy.deepcopy(source.getroot())
    for node in root.iter():
        tag = _tag(node)
        if not tag or node is root or tag in CONTAINERS | DEFINITIONS:
            continue
        if any(_tag(parent) in DEFINITIONS | {"text"} for parent in node.iterancestors()):
            continue
        if mode == "text" and tag == "text":
            continue
        if mode == "stroke" and tag in STROKES:
            # Let the renderer resolve inherited/inline/CSS strokes and transforms.
            # Preserve CSS fill styling in the original and suppress fills here.
            _override_style(node, "fill:none!important")
        else:
            _override_style(node, "display:none!important")
    etree.ElementTree(root).write(str(dest), encoding="utf-8")


def _mask(svg, width, mode):
    src = svg / f"{mode}.svg"
    png = svg / f"{mode}.png"
    subprocess.run(
        ["inkscape", str(src), "--export-area-page", f"--export-filename={png}",
         f"--export-width={width}", "--export-background-opacity=0"],
        check=True, timeout=45, capture_output=True, text=True,
    )
    with Image.open(png) as image:
        return np.array(image.convert("RGBA"))[:, :, 3] > 115


def audit(source, dest, width=1800):
    if source.resolve() == dest.resolve():
        raise ValueError("diagnostic output cannot overwrite its source")
    if not 100 <= width <= 4096:
        raise ValueError("export width must be between 100 and 4096 pixels")
    if dest.suffix.lower() != ".png":
        raise ValueError("diagnostic output must have a .png extension")
    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    svg_tree = etree.parse(str(source), parser)
    if _tag(svg_tree.getroot()) != "svg":
        raise ValueError("input must be an SVG")
    with tempfile.TemporaryDirectory(prefix="line-text-audit-") as tmp:
        temp = Path(tmp)
        for mode in ("text", "stroke"):
            trim(svg_tree, mode, temp / f"{mode}.svg")
        text = _mask(temp, width, "text")
        stroke = _mask(temp, width, "stroke")
    if text.shape != stroke.shape:
        raise ValueError("the two masks did not use the same page bounds")
    contacts = text & stroke
    overlay = np.full((*contacts.shape, 3), 255, np.uint8)
    overlay[text] = [110, 110, 110]
    overlay[stroke] = [190, 206, 218]
    overlay[contacts] = [230, 20, 40]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, prefix=f".{dest.stem}.",
                                     suffix=".png", delete=False) as handle:
        staged = Path(handle.name)
    try:
        Image.fromarray(overlay).save(staged)
        staged.replace(dest)
    finally:
        staged.unlink(missing_ok=True)
    return int(text.sum()), int(stroke.sum()), int(contacts.sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, default=1800, help="diagnostic PNG width in pixels")
    args = parser.parse_args()
    try:
        text, stroke, contacts = audit(args.source, args.output, args.width)
    except FileNotFoundError as error:
        parser.exit(2, f"Audit failed: {error}. Check input and Inkscape installation.\n")
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or "").strip().splitlines()
        parser.exit(2, f"Audit failed: Inkscape returned {error.returncode}. {' / '.join(detail[-3:])}\n")
    except (ValueError, OSError, etree.XMLSyntaxError, subprocess.TimeoutExpired) as error:
        parser.exit(2, f"Audit failed: {error}\n")
    print(f"{args.source.name}: overlap={contacts}, text={text}, stroke={stroke}, width={args.width}")
    if not text or not stroke:
        print("Inconclusive: at least one mask has no visible pixels; verify the PDF manually.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
