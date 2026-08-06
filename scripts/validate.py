#!/usr/bin/env python3
"""Validate an AWS architecture .drawio file before delivering it.

Usage:
    python3 validate.py path/to/file.drawio

Prints errors and warnings. Exit code 1 if there are errors.
"""

import os
import re
import sys
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESICONS = os.path.join(BASE, "reference", "resicons.txt")
SHAPES = os.path.join(BASE, "reference", "shapes.txt")

GRICONS = {
    "group_account", "group_auto_scaling_group", "group_aws_cloud",
    "group_aws_cloud_alt", "group_aws_step_functions_workflow",
    "group_corporate_data_center", "group_ec2_instance_contents",
    "group_elastic_beanstalk", "group_iot_greengrass",
    "group_iot_greengrass_deployment", "group_on_premise", "group_region",
    "group_security_group", "group_spot_fleet", "group_vpc2",
}

# Minimum recommended spacing, in pixels.
# 180px applies between columns crossed by labeled edges. Neighbouring icons
# inside one visual cluster only need to not be cramped.
GAP_H = 110
GAP_V = 110

# Top band of a group container reserved for its own label.
CONTAINER_LABEL_BAND = 45
# Flag a container whose content leaves more dead space than this on a side.
MAX_DEAD_SPACE = 150
# A labeled edge running between two containers needs a channel this wide.
MIN_CHANNEL = 60
# Two parallel legs closer than this read as one thick line.
MIN_PARALLEL = 40
# Rough character width at fontSize 11, used to estimate label footprints.
CHAR_PX = 6.0
LINE_PX = 15.0

errors = []
warnings = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load_names(path, label):
    if not os.path.exists(path):
        warn("%s not found. Skipping that name verification." % label)
        return None
    with open(path, encoding="utf-8") as f:
        return {l.strip() for l in f if l.strip()}


def geom(cell):
    g = cell.find("mxGeometry")
    if g is None:
        return None
    try:
        return (
            float(g.get("x") or 0), float(g.get("y") or 0),
            float(g.get("width") or 0), float(g.get("height") or 0),
        )
    except ValueError:
        return None


def label_box(value, g):
    """Estimated bounding box of a bottom-positioned label under an icon."""
    text = re.sub(r"<[^>]+>", "\n", value or "")
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return None
    width = max(len(l) for l in lines) * CHAR_PX
    height = len(lines) * LINE_PX
    cx = g[0] + g[2] / 2.0
    return (cx - width / 2.0, g[1] + g[3] + 2, width, height)


def overlaps(a, b, margin=0):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (
        ax + aw + margin <= bx or bx + bw + margin <= ax
        or ay + ah + margin <= by or by + bh + margin <= ay
    )


def main(path):
    if not os.path.exists(path):
        print("File not found: %s" % path)
        return 2

    raw = open(path, encoding="utf-8").read()

    if "<mxGraphModel" not in raw:
        err("The file looks compressed. Save it from draw.io with Extras > Edit "
            "Diagram, or turn compression off, so the XML stays readable and "
            "editable.")
        print_report()
        return 1

    try:
        tree = ET.fromstring(raw)
    except ET.ParseError as e:
        err("Malformed XML: %s. A common cause is a raw <br> inside a value "
            "attribute: it must be written &lt;br&gt;." % e)
        print_report()
        return 1

    valid_names = load_names(RESICONS, "reference/resicons.txt")
    valid_shapes = load_names(SHAPES, "reference/shapes.txt")


    nodes = []   # (id, style, value, geom)
    edges = []

    # draw.io reparents a shape when it is dragged into a container, and from
    # then on its geometry is relative to that parent. Resolve to absolute.
    raw_geo, parent_of = {}, {}
    for c in tree.iter("mxCell"):
        if c.get("id") in ("0", "1"):
            continue
        parent_of[c.get("id")] = c.get("parent")
        raw_geo[c.get("id")] = geom(c)

    def absolute(cid, depth=0):
        g = raw_geo.get(cid)
        if g is None or depth > 12:
            return g
        par = parent_of.get(cid)
        if par in (None, "0", "1"):
            return g
        pg = absolute(par, depth + 1)
        if pg is None:
            return g
        return (g[0] + pg[0], g[1] + pg[1], g[2], g[3])

    for c in tree.iter("mxCell"):
        cid = c.get("id")
        if cid in ("0", "1"):
            continue
        style = c.get("style") or ""
        value = c.get("value") or ""
        g = absolute(cid)

        if c.get("edge") == "1":
            edges.append((cid, style, value, c))
        elif c.get("vertex") == "1":
            nodes.append((cid, style, value, g))

        # --- icon names ---
        for m in re.finditer(r"resIcon=mxgraph\.aws4\.([a-zA-Z0-9_]+)", style):
            name = m.group(1)
            if valid_names is not None and name not in valid_names:
                if valid_shapes is not None and name in valid_shapes:
                    warn("[%s] draws mxgraph.aws4.%s on a colored service tile. "
                         "It renders, but that stencil is a Resource, not a "
                         "Service. AWS reserves the filled tile for services "
                         "and draws resources as an outline glyph. Use the "
                         "plain shape style from reference/shapes.txt."
                         % (cid, name))
                else:
                    err("[%s] resIcon is not in the current palette: "
                        "mxgraph.aws4.%s. Most likely a typo, so check "
                        "reference/resicons.txt. A few legacy stencils still "
                        "render without being listed there, so if you are "
                        "certain, confirm by opening the file." % (cid, name))

        for m in re.finditer(r"grIcon=mxgraph\.aws4\.([a-zA-Z0-9_]+)", style):
            name = m.group(1)
            if name not in GRICONS:
                extra = ""
                if name == "group_subnet":
                    extra = (" There is no group_subnet: use a recolored "
                             "group_security_group, see reference/groups.md.")
                err("[%s] grIcon is not in the current palette: "
                    "mxgraph.aws4.%s.%s Legacy names such as group_vpc still "
                    "render, but the current one is group_vpc2."
                    % (cid, name, extra))

        # --- plain shape names (VPC sub-components, actors, etc.) ---
        m = re.search(r"shape=mxgraph\.aws4\.([a-zA-Z0-9_]+)", style)
        if m and m.group(1) not in ("resourceIcon", "group"):
            nm = m.group(1)
            if (valid_shapes is not None and valid_names is not None
                    and nm not in valid_shapes and nm not in valid_names):
                err("[%s] shape does not exist: mxgraph.aws4.%s. Look it up in "
                    "reference/shapes.txt." % (cid, nm))
            if "points=[" not in style:
                err("[%s] mxgraph.aws4.%s has no points array. The palette "
                    "version omits it, so arrows cannot be repositioned. Add "
                    "the 16-anchor array." % (cid, nm))

        # --- anchor array ---
        if "shape=mxgraph.aws4.resourceIcon" in style and "points=[" not in style:
            err("[%s] resourceIcon node without the points array. Arrows cannot "
                "be repositioned by hand. Add the 16-anchor array." % cid)

        if "shape=mxgraph.aws4.group" in style and "points=[" not in style:
            warn("[%s] group container without the points array." % cid)

        # --- line breaks ---
        if "html=1" in style and "\n" in value and "<br" not in value:
            err("[%s] line break without &lt;br&gt; in an html=1 label. It will "
                "render as a space." % cid)

        # --- size ---
        if "resourceIcon" in style and g and (g[2] < 60 or g[3] < 60):
            warn("[%s] icon smaller than 60px, the label may get cramped." % cid)

    if "&#10;" in raw:
        err("The file contains &#10; in at least one label. Replace it with "
            "&lt;br&gt; or it will not produce a line break.")

    # --- hand-written waypoints ---
    with_wp, no_ortho, no_bg = [], [], []
    for cid, style, value, cell in edges:
        g = cell.find("mxGeometry")
        if g is not None and g.find("Array[@as='points']") is not None:
            with_wp.append(cid)
        if "orthogonalEdgeStyle" not in style:
            no_ortho.append(cid)
        if value.strip() and "labelBackgroundColor" not in style:
            no_bg.append(cid)

    if no_ortho:
        warn("%d edges without orthogonalEdgeStyle: %s"
            % (len(no_ortho), ", ".join(no_ortho[:8])))
    if no_bg:
        warn("%d edge labels without labelBackgroundColor=#ffffff, they may be "
            "unreadable where lines cross: %s"
            % (len(no_bg), ", ".join(no_bg[:8])))

    # --- overlap and spacing ---
    icons = [(cid, g) for cid, style, value, g in nodes
             if g and "mxgraph.aws4." in style
             and "shape=mxgraph.aws4.group" not in style]

    for i in range(len(icons)):
        for j in range(i + 1, len(icons)):
            aid, ag = icons[i]
            bid, bg = icons[j]
            if overlaps(ag, bg):
                err("[%s] and [%s] overlap." % (aid, bid))
                continue
            dx = abs(ag[0] - bg[0])
            dy = abs(ag[1] - bg[1])
            # misma fila aproximada
            if dy < 40 and 0 < dx < GAP_H:
                warn("[%s] and [%s] are %dpx apart horizontally. If a labeled edge "
                    "runs between them, raise it to 180px." % (aid, bid, dx))
            if dx < 40 and 0 < dy < GAP_V:
                warn("[%s] and [%s] are %dpx apart vertically. %dpx recommended."
                    % (aid, bid, dy, GAP_V))

    # --- root container containment ---
    cloud = [(cid, g) for cid, style, value, g in nodes
            if "group_aws_cloud" in style and g]
    if cloud:
        ncid, ng = cloud[0]
        for cid, g in icons:
            if not (ng[0] <= g[0] and ng[1] <= g[1]
                    and g[0] + g[2] <= ng[0] + ng[2]
                    and g[1] + g[3] <= ng[1] + ng[3]):
                warn("[%s] sits outside the AWS Cloud container [%s]. Only correct if "
                    "it is an external actor." % (cid, ncid))

    containers = [(cid, style, value, g) for cid, style, value, g in nodes
                  if "shape=mxgraph.aws4.group" in style and g]

    # --- container label band ---
    for ccid, cstyle, cvalue, cg in containers:
        text = re.sub(r"<[^>]+>", " ", cvalue or "")
        label_w = max(len(text.strip()) * CHAR_PX, 120) + 40  # icon + padding
        band = (cg[0], cg[1], min(label_w, cg[2]), CONTAINER_LABEL_BAND)
        for cid, g in icons:
            if cid == ccid:
                continue
            if overlaps(band, g):
                err("[%s] overlaps the label of container [%s]. Move it down, "
                    "or slide it right along the border, clear of the label."
                    % (cid, ccid))

    # --- label footprints ---
    boxes = []
    for cid, style, value, g in nodes:
        if not g or "mxgraph.aws4." not in style:
            continue
        if "shape=mxgraph.aws4.group" in style:
            continue
        lb = label_box(value, g)
        if lb:
            boxes.append((cid, lb))

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if overlaps(boxes[i][1], boxes[j][1]):
                err("[%s] and [%s] have overlapping labels. A labeled icon is "
                    "as wide as its label, not 78px. Shorten the labels or "
                    "widen the column." % (boxes[i][0], boxes[j][0]))
    for lcid, lb in boxes:
        for icid, g in icons:
            if icid != lcid and overlaps(lb, g):
                err("[%s] label runs into icon [%s]." % (lcid, icid))

    # --- edges routed through a third node ---
    pos = {cid: g for cid, g in icons}
    for cid, style, value, cell in edges:
        s_, t_ = cell.get("source"), cell.get("target")
        if s_ not in pos or t_ not in pos:
            continue
        a, b = pos[s_], pos[t_]
        g = cell.find("mxGeometry")
        wps = []
        if g is not None:
            arr = g.find("Array[@as='points']")
            if arr is not None:
                for pt in arr:
                    try:
                        wps.append((float(pt.get("x")), float(pt.get("y"))))
                    except (TypeError, ValueError):
                        pass
        # A waypoint ends the first leg early, so the edge never reaches the
        # target's column or row along that axis.
        first_x = wps[0][0] if wps else b[0]
        last_x = wps[-1][0] if wps else a[0]
        first_y = wps[0][1] if wps else b[1]
        last_y = wps[-1][1] if wps else a[1]

        def _anchor(kind, axis):
            m = re.search(r"%s%s=([0-9.]+)" % (kind, axis), style)
            return float(m.group(1)) if m else None

        # An edge only travels along a node's row if it leaves or arrives
        # sideways. exitY/entryY of 0 or 1 means it goes vertically first.
        horiz = []
        if _anchor("exit", "Y") in (None, 0.5):
            horiz.append(a)
        if _anchor("entry", "Y") in (None, 0.5):
            horiz.append(b)
        vert = []
        if _anchor("exit", "X") in (None, 0.5):
            vert.append(a)
        if _anchor("entry", "X") in (None, 0.5):
            vert.append(b)

        for ocid, og in icons:
            if ocid in (s_, t_):
                continue
            for ref, lo, hi in ((a, a[0], first_x), (b, last_x, b[0])):
                if ref not in horiz:
                    continue
                if abs(og[1] - ref[1]) < 40 and \
                        min(lo, hi) < og[0] < max(lo, hi):
                    err("[%s] runs from [%s] to [%s] straight through [%s]. "
                        "Route it through a free anchor or move the nodes."
                        % (cid, s_, t_, ocid))
                    break
            for ref, lo, hi in ((a, a[1], first_y), (b, last_y, b[1])):
                if ref not in vert:
                    continue
                if abs(og[0] - ref[0]) < 40 and \
                        min(lo, hi) < og[1] < max(lo, hi):
                    err("[%s] runs from [%s] to [%s] straight through [%s]. "
                        "Route it through a free anchor or move the nodes."
                        % (cid, s_, t_, ocid))
                    break

    # --- channels between sibling containers ---
    labeled_edges = any((v or "").strip() for _, _, v, _ in edges)
    if labeled_edges:
        for i in range(len(containers)):
            for j in range(i + 1, len(containers)):
                acid, _, _, ag = containers[i]
                bcid, _, _, bg = containers[j]
                # only siblings, i.e. neither contains the other
                if (ag[0] <= bg[0] and ag[1] <= bg[1]
                        and bg[0] + bg[2] <= ag[0] + ag[2]
                        and bg[1] + bg[3] <= ag[1] + ag[3]):
                    continue
                if (bg[0] <= ag[0] and bg[1] <= ag[1]
                        and ag[0] + ag[2] <= bg[0] + bg[2]
                        and ag[1] + ag[3] <= bg[1] + bg[3]):
                    continue
                # stacked vertically and horizontally aligned
                if not (ag[0] < bg[0] + bg[2] and bg[0] < ag[0] + ag[2]):
                    continue
                gap = (max(ag[1], bg[1])
                       - min(ag[1] + ag[3], bg[1] + bg[3]))
                if 0 < gap < MIN_CHANNEL:
                    warn("[%s] and [%s] leave a %dpx channel between them. "
                         "A labeled edge routed through there will sit on top "
                         "of both borders. %dpx minimum."
                         % (acid, bcid, gap, MIN_CHANNEL))

    # --- edge label padding ---
    unpadded = [cid for cid, st, v, c in edges
                if (v or "").strip() and not (v.startswith("\u00a0")
                                              or v.startswith("&#160;"))]
    if unpadded:
        warn("%d edge labels have no side padding: %s. draw.io fits the label "
             "background tightly to the text, so it touches the line. Wrap "
             "each label in &#160; on both sides."
             % (len(unpadded), ", ".join(unpadded[:8])))

    # --- orphan nodes ---
    connected = set()
    for cid, st, v, cell in edges:
        connected.add(cell.get("source"))
        connected.add(cell.get("target"))
    for cid, g in icons:
        if cid not in connected:
            warn("[%s] has no edges. A resource nothing reads from or writes "
                 "to is usually a gap in the source description, not a real "
                 "dead end. Ask before shipping it." % cid)

    # --- parallel waypoint legs too close together ---
    legs_v, legs_h = [], []
    for cid, style, value, cell in edges:
        g = cell.find("mxGeometry")
        arr = g.find("Array[@as='points']") if g is not None else None
        if arr is None:
            continue
        pts = []
        for pt in arr:
            try:
                pts.append((float(pt.get("x")), float(pt.get("y"))))
            except (TypeError, ValueError):
                pass
        for k in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[k], pts[k + 1]
            if abs(x1 - x2) < 2 and abs(y1 - y2) > 20:
                legs_v.append((cid, x1, min(y1, y2), max(y1, y2)))
            elif abs(y1 - y2) < 2 and abs(x1 - x2) > 20:
                legs_h.append((cid, y1, min(x1, x2), max(x1, x2)))

    def _too_close(legs, axis):
        for i in range(len(legs)):
            for j in range(i + 1, len(legs)):
                acid, apos, alo, ahi = legs[i]
                bcid, bpos, blo, bhi = legs[j]
                if acid == bcid:
                    continue
                overlap = min(ahi, bhi) - max(alo, blo)
                d = abs(apos - bpos)
                if overlap > 40 and d < MIN_PARALLEL:
                    warn("[%s] and [%s] run parallel %dpx apart along %s for "
                         "%dpx. Under %dpx they read as one line. Move one to "
                         "another channel."
                         % (acid, bcid, d, axis, overlap, MIN_PARALLEL))

    _too_close(legs_v, "a vertical channel")
    _too_close(legs_h, "a horizontal band")

    # --- dead space inside containers ---
    for ccid, cstyle, cvalue, cg in containers:
        inner = [g for cid, g in icons
                 if cg[0] <= g[0] and cg[1] <= g[1]
                 and g[0] + g[2] <= cg[0] + cg[2]
                 and g[1] + g[3] <= cg[1] + cg[3]]
        inner += [g for cid, st, v, g in containers
                  if cid != ccid and g and cg[0] < g[0] and cg[1] < g[1]
                  and g[0] + g[2] < cg[0] + cg[2]
                  and g[1] + g[3] < cg[1] + cg[3]]
        if not inner:
            continue
        left = min(g[0] for g in inner) - cg[0]
        right = (cg[0] + cg[2]) - max(g[0] + g[2] for g in inner)
        bottom = (cg[1] + cg[3]) - max(g[1] + g[3] for g in inner)
        for side, v in (("left", left), ("right", right), ("bottom", bottom)):
            if v > MAX_DEAD_SPACE:
                warn("[%s] has %dpx of dead space on the %s. Tighten the "
                     "container." % (ccid, v, side))

    print_report()
    return 1 if errors else 0


def print_report():
    if errors:
        print("ERRORS (%d)" % len(errors))
        for e in errors:
            print("  x %s" % e)
        print()
    if warnings:
        print("WARNINGS (%d)" % len(warnings))
        for a in warnings:
            print("  ! %s" % a)
        print()
    if not errors and not warnings:
        print("No findings. The diagram passes validation.")
    elif not errors:
        print("No errors. Review the warnings before delivering.")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    try:
        sys.exit(main(sys.argv[1]))
    except BrokenPipeError:
        os._exit(0)
