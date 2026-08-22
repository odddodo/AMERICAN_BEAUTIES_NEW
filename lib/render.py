# -*- coding: utf-8 -*-
"""
render.py -- shared, part-agnostic downstream rendering engine. Consumes ANY resolver's
canonical keys/values/segments output (chest, head, or a future limb) and computes the
per-segment stacked-trapezoid geometry as plain (x, y) point lists -- no RhinoCommon here,
so it is fully testable without Rhino (see scripts/validate.py). The GHPython-facing
render_body_gh.py wraps this with Polyline/Color construction only; it never builds a
surface, per the resolver's own "no geometry" rule (MARKET_BODY.md Sec 2.1) -- this file
is the downstream half the spec calls "the user's."

GHPython-compatible: no f-strings, no walrus operator.
"""
import csv as _csv


def group_by_segment(keys, values, segments):
    """'<part>.<segment>.<field>' keys -> {segment: {field: value}}."""
    fields = dict((s, {}) for s in segments)
    for k, v in zip(keys, values):
        toks = k.split(".")
        if len(toks) < 3:
            continue
        seg = toks[-2]
        field = toks[-1]
        if seg in fields:
            fields[seg][field] = v
    return fields


def segment_parts(keys, segments):
    """-> {segment: part}, read off the same keys (so the renderer never needs to be
    told which part it's drawing)."""
    out = {}
    for k in keys:
        toks = k.split(".")
        if len(toks) >= 3:
            part, seg = toks[0], toks[-2]
            if seg in segments and seg not in out:
                out[seg] = part
    return out


def strip_frame_suffix(keys):
    """A resolver's strip_n>1 output suffixes every key '....<field>.fN' (bodylib.
    emit_strip). -> (base_keys, frame_indices) with the '.fN' removed from each key and
    parsed into a parallel int list; or (keys, None) unchanged if no key is
    strip-suffixed (frame_indices is None -> single-frame/ordinary output). Doing this
    once up front lets group_by_segment/segment_parts work unmodified on base_keys."""
    out_keys, frames = [], []
    any_suffixed = False
    for k in keys:
        base, sep, suf = k.rpartition(".")
        if sep and len(suf) > 1 and suf[0] == "f" and suf[1:].isdigit():
            out_keys.append(base)
            frames.append(int(suf[1:]))
            any_suffixed = True
        else:
            out_keys.append(k)
            frames.append(0)
    return out_keys, (frames if any_suffixed else None)


def load_colors(path):
    """shared/colors.csv -> {'<part>.<segment>': (r, g, b)}."""
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                out[row["key"]] = (int(row["r"]), int(row["g"]), int(row["b"]))
            except (KeyError, ValueError):
                pass
    finally:
        f.close()
    return out


MIN_W = 2.0   # floor on any drawn width, in output units (post-scale)
MIN_H = 2.0   # floor on any drawn height, in output units


def stack_quads(keys, values, segments, scale=100.0, total_h=170.0, min_w=MIN_W, min_h=MIN_H):
    """-> list of (segment, quad_points, top_w, bottom_w, height); quad_points is None
    if that segment's top/bottom/thickness aren't all present.

    quad_points is a closed pentagon (top-left, top-right, bottom-right, bottom-left,
    back to top-left) as 5 (x, y) tuples, stacked top -> bottom starting at
    y = +total_h/2, in `segments` order (proximal -> distal) -- same convention as the
    legacy chest_torso_ghpython.py geometry, just driven by the resolver's normalised
    top/bottom/thickness instead of hand-tuned width functions.

    top_w/bottom_w/height are floored at min_w/min_h (legacy MIN_W/MIN_H convention,
    dropped by mistake in the first v2 rewrite): `top`/`bottom` are 0..1 normalised
    widths that legitimately clamp to exactly 0.0 or 1.0 -- e.g. head.crown collapsing
    to zero with a strongly negative sigma clamps `bottom` to 0.0 exactly. Without a
    floor, that produces two coincident pentagon points (a zero-length edge), which
    Rhino reports as an invalid PolylineCurve. The floor keeps the shape's story (a
    near-zero segment still reads as near-zero) without ever degenerating the curve."""
    fields = group_by_segment(keys, values, segments)
    out = []
    vtop = total_h / 2.0
    for seg in segments:
        f = fields.get(seg, {})
        top, bottom, thickness = f.get("top"), f.get("bottom"), f.get("thickness")
        if top is None or bottom is None or thickness is None:
            out.append((seg, None, None, None, None))
            continue
        top_w = max(min_w, top * scale)
        bottom_w = max(min_w, bottom * scale)
        h = max(min_h, thickness * total_h)
        vbot = vtop - h
        quad = [(-top_w / 2.0, vtop), (top_w / 2.0, vtop), (bottom_w / 2.0, vbot),
                (-bottom_w / 2.0, vbot), (-top_w / 2.0, vtop)]
        out.append((seg, quad, top_w, bottom_w, h))
        vtop = vbot
    return out
