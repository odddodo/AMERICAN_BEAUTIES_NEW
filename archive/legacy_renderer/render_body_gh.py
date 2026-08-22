# -*- coding: utf-8 -*-
"""
render_body_gh.py -- generic downstream renderer for ANY market-body resolver's output
(chest, head, or a future limb). Consumes the canonical keys/values/segments from a
part_<name>_gh.py component and builds POLYLINES ONLY -- no surfaces, no Breps
(MARKET_BODY.md Sec 2.1: the resolver builds no geometry; this is that "downstream use,"
kept in its own file so no resolver ever needs a Rhino import).

Works for every part unchanged -- it only reads the canonical
'<part>.<segment>.<field>' key format, never a part-specific config. Wire the SAME
component instance downstream of either part_chest_gh.py or part_head_gh.py (use two
instances, one per part, on the canvas).

Also handles a resolver's strip_n>1 output (keys suffixed '....<field>.fN',
MARKET_BODY.md I14): detected automatically via rn.strip_frame_suffix, and rendered as N
side-by-side bodies (a strip), each frame offset along the plane's X axis by
`frame_spacing` -- never averaged into one body, per I14/the "nothing animates" rule.

INPUTS
    keys           list of str    a resolver's `keys` output
    values         list of float  the same resolver's `values` output
    segments       list of str    the same resolver's `segments` output (proximal -> distal)
    scale          float          a segment at full domain-width (1.0) draws this many
                                  units wide (default 100.0)
    total_h        float          total stack height in units (default 170.0)
    min_w          float          floor on any drawn width, in output units (default 2.0)
                                  -- `top`/`bottom` are 0..1 normalised and legitimately
                                  clamp to exactly 0.0 (e.g. head.crown collapsing with a
                                  strongly negative sigma); without a floor that's a
                                  zero-length pentagon edge, which Rhino reports as an
                                  invalid curve
    min_h          float          floor on any drawn height, in output units (default 2.0)
    frame_spacing  float          X-axis offset between successive strip frames, in
                                  output units (default = 1.5 * scale). Ignored when
                                  `keys` isn't strip_n>1 output.
    colors         str            optional path to shared/colors.csv, for the `col`
                                  output (Item access, literal path -- see the wiring
                                  gotchas in spec/BUILD.md Sec 8 / Sec 2.7 of the master
                                  spec)
    plane          Plane          optional base plane (default World XY)

OUTPUTS
    crv   list of PolylineCurve, one per segment (or per segment-per-frame for a strip,
          frame-major), closed pentagon outline: top-left, top-right, bottom-right,
          bottom-left, back to top-left
    col   list of colours parallel to crv (empty list if `colors` isn't wired)
    info  text summary: [frame N] segment, top/bottom width, height -- or "no data"/
          "invalid curve, skipped" per segment

GHPython-compatible: no f-strings. Uses Rhino.Geometry for Polyline/Plane only -- no
Brep or tolerance handling, since this component never outputs a surface.
"""
import sys

_LIB = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body\lib"
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)
# render.py is under active development -- GHPython/IronPython caches modules by name
# across a Grasshopper session, so an edit on disk otherwise wouldn't be picked up
# until Rhino restarts. Force a fresh read every solve.
if "render" in sys.modules:
    del sys.modules["render"]
import render as rn

import Rhino.Geometry as rg
from System.Drawing import Color


def _render_one_frame(base_keys, values, segments, scale, total_h, min_w, min_h,
                       color_map, part_of, bp, x_offset, frame_label):
    crv, col, lines = [], [], []
    quads = rn.stack_quads(base_keys, values, segments, scale, total_h, min_w, min_h)
    for seg, quad, top_w, bottom_w, h in quads:
        if quad is None:
            lines.append(frame_label + seg + " : no data")
            continue
        pl = rg.Polyline()
        for (x, y) in quad:
            pl.Add(bp.PointAt(x + x_offset, y))
        c = pl.ToPolylineCurve()
        # Defense in depth: the min_w/min_h floor above should already prevent this,
        # but never hand Grasshopper a null/invalid curve if something else produces one.
        if c is None or not c.IsValid:
            lines.append(frame_label + seg + " : invalid curve, skipped")
            continue
        crv.append(c)

        rgb = color_map.get(part_of.get(seg, "") + "." + seg)
        if rgb:
            col.append(Color.FromArgb(rgb[0], rgb[1], rgb[2]))

        lines.append("%s%-10s top=%7.2f  bottom=%7.2f  height=%6.2f" %
                      (frame_label, seg, top_w, bottom_w, h))
    return crv, col, lines


def build(keys, values, segments, scale, total_h, min_w, min_h, frame_spacing, colors_path, plane):
    bp = plane if plane else rg.Plane.WorldXY
    base_keys, frame_idx = rn.strip_frame_suffix(keys)
    color_map = rn.load_colors(colors_path) if colors_path else {}
    part_of = rn.segment_parts(base_keys, segments) if colors_path else {}

    crv, col, lines = [], [], []
    if frame_idx is None:
        c, k, l = _render_one_frame(base_keys, values, segments, scale, total_h,
                                     min_w, min_h, color_map, part_of, bp, 0.0, "")
        crv += c; col += k; lines += l
    else:
        frames = {}
        for bk, v, fi in zip(base_keys, values, frame_idx):
            frames.setdefault(fi, ([], []))
            frames[fi][0].append(bk)
            frames[fi][1].append(v)
        for fi in sorted(frames):
            fkeys, fvalues = frames[fi]
            c, k, l = _render_one_frame(fkeys, fvalues, segments, scale, total_h, min_w, min_h,
                                         color_map, part_of, bp, fi * frame_spacing,
                                         "f%d " % fi)
            crv += c; col += k; lines += l

    return crv, col, "\n".join(lines)


# ---------------- main (GHPython entry point) ----------------
# Grasshopper injects keys/values/segments/scale/total_h/min_w/min_h/frame_spacing/
# colors/plane as module globals; guard with globals() so this file can also be
# `import`ed by scripts/validate.py.
if "keys" in globals():
    _scale = scale if (("scale" in globals()) and scale) else 100.0
    _total_h = total_h if (("total_h" in globals()) and total_h) else 170.0
    _min_w = min_w if (("min_w" in globals()) and min_w) else rn.MIN_W
    _min_h = min_h if (("min_h" in globals()) and min_h) else rn.MIN_H
    _frame_spacing = frame_spacing if (("frame_spacing" in globals()) and frame_spacing) else _scale * 1.5
    _colors_path = colors if ("colors" in globals() and colors) else None
    _plane = plane if ("plane" in globals() and plane) else None
    crv, col, info = build(keys, values, segments, _scale, _total_h, _min_w, _min_h,
                            _frame_spacing, _colors_path, _plane)
