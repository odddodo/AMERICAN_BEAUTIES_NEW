# export_snapshot.py -- writes snapshots/snapshot_<name>.json (BUILD.md T8,
# MARKET_BODY.md Sec 3.1). Self-contained: an AI reader with only this file and
# MARKET_BODY.md should be able to describe the window without touching the CSVs.
#
# patch_01: `window` and `render` (per-part scale/height) are both REQUIRED, never
# omitted -- neither is recoverable from the geometry, and a reader who lacks them will
# misread tapers (a taper means something different over a month than over a decade)
# and cross-part widths (parts are drawn at different scale/height, so raw widths aren't
# comparable without knowing that).
#
# Body map status (MARKET_BODY.md Sec 1.8): only chest and head are built. The four
# limbs are "to build" -- this snapshot format has room for them (an empty list, not a
# missing key) so nothing downstream has to change shape when they land.
import json
import os
import sys

ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "parts", "chest"))
sys.path.insert(0, os.path.join(ROOT, "parts", "head"))
import bodylib as bl
import part_chest_gh as chest
import part_head_gh as head

DOMAINS = bl.load_domains(os.path.join(ROOT, "shared", "domains.csv"))
SIGMA_TABLE = bl.load_sigma_table(os.path.join(ROOT, "shared", "sigma_tables.csv"))
RENDER_LIMITS = bl.load_render_limits(os.path.join(ROOT, "shared", "render_limits.csv"))
EVENTS_CSV = os.path.join(ROOT, "shared", "events.csv")
ANCHORS_CSV = os.path.join(ROOT, "shared", "anchors.csv")

# Reference render scale/height per part (MARKET_BODY.md Sec 3.1: "head s:150/h:50 vs
# chest s:200/h:150 in the reference renders"). A snapshot records whatever it actually
# used; these are just the values export()'s caller doesn't override.
DEFAULT_RENDER = {
    "chest": {"scale": 200.0, "height": 150.0},
    "head": {"scale": 150.0, "height": 50.0},
}


def _segment_rows(part, segments, fields):
    """MARKET_BODY.md Sec 3.1: 'segments key . level . sigma . top . bottom . thickness
    . flag' -- exactly these fields, one row per segment."""
    rows = []
    for seg in segments:
        f = fields[seg]
        rows.append({
            "key": part + "." + seg,
            "level": f["level"],
            "sigma": f["sigma"],
            "top": f["top"],
            "bottom": f["bottom"],
            "thickness": f["thickness"],
            "flag": f["flag"],
        })
    return rows


def _events_in_window(start, end):
    out = []
    with open(EVENTS_CSV, newline="") as f:
        import csv as _csv
        for row in _csv.DictReader(f):
            anchors = [row[k] for k in ("start", "end", "key_date") if row[k]]
            in_window = False
            for a in anchors:
                parts = a.split("-")
                y = int(parts[0])
                m = int(parts[1]) if len(parts) > 1 else 6
                t = y + (m - 1) / 12.0
                if start <= t <= end:
                    in_window = True
                    break
            if in_window:
                out.append({"event": row["event"], "type": row["type"],
                            "start": row["start"], "end": row["end"],
                            "key_date": row["key_date"], "source": row["source"]})
    return out


def _anchor_frac(datestr, default):
    """'YYYY-MM' or 'YYYY' -> fractional year; blank -> `default` (AMENDMENT_03 Sec 4:
    an absence row's blank `from` means 'since before the record begins')."""
    if not datestr:
        return default
    parts = datestr.split("-")
    y = int(parts[0])
    m = int(parts[1]) if len(parts) > 1 else 1
    return y + (m - 1) / 12.0


def _anchors_in_window(start, end):
    """shared/anchors.csv rows whose [from,to] overlaps [start,end] -- the dating
    protocol (MARKET_BODY.md Sec 3.2b) reads this file first, before any taper."""
    out = []
    if not os.path.exists(ANCHORS_CSV):
        return out
    with open(ANCHORS_CSV, newline="") as f:
        import csv as _csv
        for row in _csv.DictReader(f):
            a_from = _anchor_frac(row["from"], float("-inf"))
            a_to = _anchor_frac(row["to"], float("inf"))
            if a_from <= end and a_to >= start:
                out.append({"key": row["key"], "fact": row["fact"], "from": row["from"],
                            "to": row["to"], "type": row["type"]})
    return out


def export(name, start, end, resolution="annual", render=None):
    """render: optional {"chest": {"scale":..,"height":..}, "head": {...}} override;
    defaults to DEFAULT_RENDER. Always written to the snapshot -- see module docstring."""
    render = render or DEFAULT_RENDER

    chest_csv = os.path.join(ROOT, "parts", "chest", "part_chest.csv")
    chest_csv_m = os.path.join(ROOT, "parts", "chest", "part_chest_monthly.csv")
    head_csv = os.path.join(ROOT, "parts", "head", "part_head.csv")

    chest_fields = chest.resolve_part(start, end, chest_csv, chest_csv_m, DOMAINS, SIGMA_TABLE)
    bl.apply_render_limits(chest_fields, chest.SEGMENTS, *RENDER_LIMITS[("chest", False)])
    head_fields = head.resolve_part(start, end, head_csv, DOMAINS, SIGMA_TABLE)
    bl.apply_render_limits(head_fields, head.SEGMENTS, *RENDER_LIMITS[("head", False)])

    # TASKS_BONDS_STRUCTURAL.md Task 2: part_total's home (bl.build_part_scalars) is
    # carried into the snapshot too, not just the live GH component's JSON export.
    # chest/head always emit the fixed None shape (MARKET_BODY.md Sec 1.5: part_total
    # is meaningful only for limbs) -- this mirrors exactly what their own run()
    # already returns, not recomputed differently here.
    part_scalars = {
        "head": bl.build_part_scalars(None, "absent"),
        "chest": bl.build_part_scalars(None, "absent"),
    }

    snapshot = {
        "window": {"start": start, "end": end, "resolution": resolution},
        "render": render,
        "segments": (_segment_rows("head", head.SEGMENTS, head_fields) +
                     _segment_rows("chest", chest.SEGMENTS, chest_fields)),
        "part_scalars": part_scalars,
        # MARKET_BODY.md Sec 3.1: "data_frac -- share of extent that is data, joints and
        # spacers occupy the rest". Not measured here -- this script resolves fields only
        # (Sec 2.1: resolvers build no geometry), so joint/spacer extent doesn't exist yet
        # to divide against. Blank/None per Sec 3.1's own rule ("if a field is blank, it
        # is not measured -- say so rather than inferring it"), not fabricated.
        "data_frac": None,
        "context": {
            "note": ("Only chest and head are built (MARKET_BODY.md Sec 1.8); the four "
                     "limbs (equities, commodities, bonds, real estate) are not yet "
                     "represented here -- absence is a build-status fact, not a signal."),
            "limbs": [],
        },
        "events": _events_in_window(start, end),
        "anchors": _anchors_in_window(start, end),
        "spec_ref": "MARKET_BODY.md v2 -- see Sec 2.2 for key naming, Sec 3 for reading "
                    "protocol, Sec 3.2b for the dating protocol (read anchors before taper)",
    }

    out_path = os.path.join(ROOT, "snapshots", "snapshot_" + name + ".json")
    with open(out_path, "w") as f:
        json.dump(snapshot, f, indent=2)
    print("wrote", out_path)
    return snapshot


if __name__ == "__main__":
    export("dotcom_1999_2002", 1999.0, 2002.0)
