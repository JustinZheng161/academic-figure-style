"""Read and apply the documented, executable subset of figure-style.json."""
from pathlib import Path
import hashlib
import json
import math
import re

from matplotlib import font_manager, rcParams

COLORS = {
    "ink": "#24272a", "muted": "#6c7479",
    "class_a": "#77c7b0", "class_b": "#df8abe", "class_c": "#9aa8d0", "class_d": "#f59e79",
    "probe_1": "#ac3538", "probe_2": "#e99748", "probe_3": "#818498", "probe_4": "#39498d",
}
RAMPS = {
    'signed': ['#3887ad','#a5cede','#f8f9f6','#f5b495','#c95742'],
    'effect': ['#225894','#529bc0','#f7faf8','#ec967c','#8e1430'],
    'count': ['#fffdfb','#f6d1cc','#e97aa6','#a11278'],
    'density': ['#fbfcfe','#daeaf3','#93b5cc','#717fb2','#82378d'],
}
SCHEMA = {
    "canvas": {"width_mm": None, "aspect_ratio": None},
    "typography": {"family": None, "point_sizes": dict(body=None, axis=None, legend=None, panel_label=None, title=None, note=None)},
    "strokes": {"axis_pt": None, "series_pt": None},
    "palette": {"semantic_colors": dict.fromkeys(COLORS), "ramps": dict.fromkeys(RAMPS)},
    "axes": {"tick_direction": None, "category_label_wrap": None, "category_label_rotation": None},
    "layout": {"axes_bounds": None, "legend_y": None},
}
MANUAL = {"reference_sources","deviations","layout.panel_grid","layout.gutters_mm","layout.visual_hierarchy","annotations","canvas.margin_ratios",
          "typography.weights","strokes.line_styles","strokes.markers","palette.scale_type",
          "axes.tick_density","axes.spines","axes.grid"}

def _fields(node, schema, path=""):
    if not isinstance(node, dict):
        raise ValueError(f"{path or 'figure-style'} must be an object")
    for key, value in node.items():
        p = f"{path}.{key}" if path else key
        if p in MANUAL:
            continue
        if key not in schema:
            raise ValueError(f"unknown executable field: {p}")
        if isinstance(schema[key], dict):
            _fields(value, schema[key], p)

def _numeric(value, label, lo, hi):
    if isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError(f"{label} must be between {lo} and {hi}")
    return float(value)

def _color(value):
    if not isinstance(value,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",value):
        raise ValueError(f"expected #RRGGBB, got {value!r}")
    return value.lower()

def _at(node,*path):
    for k in path:
        node=node.get(k,{})
    return None if node == {} else node

class Style:
    def __init__(self, file, width, aspect, body, axis):
        raw = file.read_bytes() if file else None
        self.source_sha256 = hashlib.sha256(raw).hexdigest() if raw is not None else None
        self.data = json.loads(raw) if raw is not None else {}
        _fields(self.data, SCHEMA)
        def read(*path, default):
            v = _at(self.data,*path)
            return default if v is None else v
        self.width = _numeric(read("canvas","width_mm",default=width),"width_mm",40,300)
        self.aspect = _numeric(read("canvas","aspect_ratio",default=aspect),"aspect_ratio (width/height)",.4,4)
        self.family = read("typography","family",default="DejaVu Sans")
        if not isinstance(self.family,str) or not self.family.strip():
            raise ValueError("typography.family must be a non-empty font family")
        try:
            font = font_manager.findfont(font_manager.FontProperties(family=[self.family]),fallback_to_default=False)
        except ValueError as e:
            raise ValueError(f"requested font is not installed: {self.family}") from e
        self.resolved_family = font_manager.FontProperties(fname=font).get_name()
        self.body = _numeric(read("typography","point_sizes","body",default=body),"body",4,36)
        self.font_sizes = self.data.get("typography",{}).get("point_sizes",{})
        for role in ("axis","legend","panel_label","title","note"):
            if self.font_sizes.get(role) is not None:
                _numeric(self.font_sizes[role],role,4,36)
        self.scale = self.body / body
        self.axis_pt = _numeric(read("strokes","axis_pt",default=axis),"axis_pt",.1,5)
        self.series_pt = read("strokes","series_pt",default=None)
        if self.series_pt is not None:
            self.series_pt = _numeric(self.series_pt,"series_pt",.1,8)
        self.direction = read("axes","tick_direction",default="out")
        if self.direction not in ("in","out","inout"):
            raise ValueError("tick_direction must be in, out or inout")
        self.axes_bounds = read("layout","axes_bounds",default=None)
        if self.axes_bounds is not None:
            b=self.axes_bounds
            if not isinstance(b,list) or len(b)!=4:
                raise ValueError("layout.axes_bounds must be [left,bottom,width,height]")
            b=[_numeric(v,"axes_bounds",0,1) for v in b]
            if min(b[2:])<=0 or b[0]+b[2]>1 or b[1]+b[3]>1:
                raise ValueError("axes_bounds must fit the canvas and have positive area")
            self.axes_bounds=b
        self.legend_y = read("layout","legend_y",default=None)
        if self.legend_y is not None:
            self.legend_y=_numeric(self.legend_y,"legend_y",0,1)
        self.category_rotation = read("axes","category_label_rotation",default=None)
        if self.category_rotation is not None:
            self.category_rotation=_numeric(self.category_rotation,"category_label_rotation",0,90)
        self.category_wrap = read("axes","category_label_wrap",default=None)
        if self.category_wrap is not None:
            if isinstance(self.category_wrap,bool) or not isinstance(self.category_wrap,int):
                raise ValueError("category_label_wrap must be an integer")
            _numeric(self.category_wrap,"category_label_wrap",4,30)
        self.colors = {k:_color(read("palette","semantic_colors",k,default=v)) for k,v in COLORS.items()}
        self.ramps = {}
        for k, baseline in RAMPS.items():
            ramp = read("palette","ramps",k,default=baseline)
            if not isinstance(ramp,list) or not 2 <= len(ramp) <= 16:
                raise ValueError(f"palette.ramps.{k} must have 2–16 stops")
            self.ramps[k] = [_color(v) for v in ramp]

    @property
    def figsize(self):
        return self.width/25.4, self.width/(25.4*self.aspect)

    def size(self, role, default):
        value = self.font_sizes.get(role)
        return default*self.scale if value is None else value

    def line(self, default):
        return default if self.series_pt is None else self.series_pt

    def apply(self, salt, tick_length=None):
        ink=self.colors["ink"]
        rcParams.update({
            'font.family':[self.resolved_family],'font.size':self.body,
            'axes.labelsize':self.size("axis",self.body/self.scale),
            'xtick.labelsize':self.size("axis",self.body/self.scale),
            'ytick.labelsize':self.size("axis",self.body/self.scale),
            'axes.labelcolor':ink,'axes.edgecolor':ink,'text.color':ink,
            'xtick.color':ink,'ytick.color':ink,'xtick.direction':self.direction,'ytick.direction':self.direction,
            'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':self.axis_pt,
            'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':salt,'savefig.facecolor':'white',
        })
        if tick_length is not None:
            rcParams.update({'xtick.major.size':tick_length,'ytick.major.size':tick_length})

    def receipt(self, outdir, name, realized_roles):
        """Report actual render settings separately from metadata/manual design decisions."""
        if self.source_sha256 is None:
            return
        relevant = set(realized_roles)
        manual = {p:_at(self.data,*p.split(".")) for p in sorted(MANUAL)}
        manual = {p:v for p,v in manual.items() if v not in (None, [], {})}
        requested = self.data.get("palette",{}).get("semantic_colors",{})
        requested_ramps = self.data.get("palette",{}).get("ramps",{})
        extra = {
          f"palette.semantic_colors.{k}":v for k,v in requested.items()
          if k not in relevant and v is not None
        } | {
          f"palette.ramps.{k}":v for k,v in requested_ramps.items()
          if k not in relevant and v is not None
        }
        extra.update({f"typography.point_sizes.{k}":v for k,v in self.font_sizes.items()
                      if k not in relevant and k not in {'body','axis'} and v is not None})
        optional = {"layout.axes_bounds":self.axes_bounds,"layout.legend_y":self.legend_y,
                    "axes.category_label_wrap":self.category_wrap,"axes.category_label_rotation":self.category_rotation}
        if name != "grouped-bars":
            extra.update({k:v for k,v in optional.items() if v is not None})
        (outdir/f"{name}-style-receipt.json").write_text(json.dumps({
            "source_sha256":self.source_sha256,
            "width_mm":self.width,"height_mm":self.width/self.aspect,
            "font_requested":self.family,"font_rendered":self.resolved_family,
            "body_pt":self.body,"font_role_overrides_pt":{k:v for k,v in self.font_sizes.items()
                if v is not None and (k in relevant or k in {'body','axis'})},
            "axis_pt":self.axis_pt,"series_pt_override":self.series_pt,"tick_direction":self.direction,
            "grouped_bar_layout":{k:v for k,v in optional.items() if name=="grouped-bars" and v is not None},
            "colors":{k:v for k,v in self.colors.items() if k in relevant},
            "ramps":{k:v for k,v in self.ramps.items() if k in relevant},
            "manual_or_metadata_not_automatically_rendered":manual,
            "requested_but_not_used_by_this_renderer":extra,
        },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def from_cli(parser, path: Path | None, **kwargs):
    try:
        return Style(path, **kwargs)
    except (OSError, ValueError, TypeError) as e:
        parser.error(str(e))
