"""Helper used to generate the example diagrams in this repository.

Not part of the skill. It exists so the examples stay consistent with the spec
in SKILL.md and can be regenerated after a rule changes.
"""

ANCHORS = ("points=[[0,0,0],[0.25,0,0],[0.5,0,0],[0.75,0,0],[1,0,0],[0,1,0],"
           "[0.25,1,0],[0.5,1,0],[0.75,1,0],[1,1,0],[0,0.25,0],[0,0.5,0],"
           "[0,0.75,0],[1,0.25,0],[1,0.5,0],[1,0.75,0]];")
GROUP_ANCHORS = ("points=[[0,0],[0.25,0],[0.5,0],[0.75,0],[1,0],[1,0.25],[1,0.5],"
                 "[1,0.75],[1,1],[0.75,1],[0.5,1],[0.25,1],[0,1],[0,0.75],"
                 "[0,0.5],[0,0.25]];")
NB = "&#160;"

STORAGE, COMPUTE, NET, DB = "#7AA116", "#ED7100", "#8C4FFF", "#C925D1"
SECURITY, MGMT, INTEG, GREY = "#DD344C", "#E7157B", "#E7157B", "#7D8998"


def icon(name, fill, size=11):
    """A service icon from reference/resicons.txt."""
    return (f"sketch=0;{ANCHORS}outlineConnect=0;fontColor=#232F3E;fillColor={fill};"
            "strokeColor=#ffffff;dashed=0;verticalLabelPosition=bottom;"
            f"verticalAlign=top;align=center;html=1;fontSize={size};fontStyle=0;"
            f"aspect=fixed;shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{name};")


def shape(name, fill=NET, size=11):
    """A plain shape from reference/shapes.txt: VPC parts, actors, ALB."""
    return (f"sketch=0;{ANCHORS}outlineConnect=0;fontColor=#232F3E;gradientColor=none;"
            f"fillColor={fill};strokeColor=none;dashed=0;verticalLabelPosition=bottom;"
            f"verticalAlign=top;align=center;html=1;fontSize={size};fontStyle=0;"
            f"aspect=fixed;pointerEvents=1;shape=mxgraph.aws4.{name};")


def group(gr, stroke, font, fill="none", extra=""):
    """A group container from reference/groups.md."""
    return (f"{GROUP_ANCHORS}outlineConnect=0;gradientColor=none;html=1;whiteSpace=wrap;"
            f"fontSize=12;fontStyle=0;shape=mxgraph.aws4.group;grIcon=mxgraph.aws4.{gr};"
            f"strokeColor={stroke};fillColor={fill};verticalAlign=top;align=left;"
            f"spacingLeft=30;fontColor={font};dashed=0;{extra}")


AZ_BOX = ("rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#00A4A6;"
          "dashed=1;dashPattern=8 8;verticalAlign=top;align=left;spacingLeft=10;"
          "spacingTop=6;fontColor=#00A4A6;fontSize=12;")
TITLE = ("text;html=1;align=left;verticalAlign=middle;fontSize=18;fontStyle=1;"
         "fontColor=#232F3E;")

CLOUD = group("group_aws_cloud_alt", "#232F3E", "#232F3E")
REGION = group("group_region", "#00A4A6", "#147EBA", "none", "dashed=1;")
VPC = group("group_vpc2", "#8C4FFF", "#8C4FFF")
PUBLIC_SUBNET = group("group_security_group", "#7AA116", "#248814", "#F2F6E8",
                      "grStroke=0;")
PRIVATE_SUBNET = group("group_security_group", "#00A4A6", "#147EBA", "#E6F6F7",
                       "grStroke=0;")


def edge(color="#232F3E", exit_=None, entry=None, dashed=False, extra=""):
    s = ("edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;fontSize=11;"
         f"strokeColor={color};endArrow=blockThin;endFill=1;"
         "labelBackgroundColor=#ffffff;")
    if exit_:
        s += f"exitX={exit_[0]};exitY={exit_[1]};exitPerimeter=0;"
    if entry:
        s += f"entryX={entry[0]};entryY={entry[1]};entryPerimeter=0;"
    if dashed:
        s += "dashed=1;"
    return s + extra


def render(path, title, nodes, edges, page=(1600, 1200)):
    """nodes: (id, label, style, x, y, w, h)
       edges: (id, label, source, target, style, waypoints, label_pos)"""
    out = ['<mxfile host="app.diagrams.net" agent="drawio-aws-reference">',
           f'  <diagram id="{title}" name="{title}">',
           f'    <mxGraphModel dx="1600" dy="1200" grid="0" gridSize="10" guides="1" '
           f'tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" '
           f'pageWidth="{page[0]}" pageHeight="{page[1]}" math="0" shadow="0">',
           '      <root>',
           '        <mxCell id="0" />',
           '        <mxCell id="1" parent="0" />']
    for cid, label, style, x, y, w, h in nodes:
        out.append(f'        <mxCell id="{cid}" value="{label}" style="{style}" '
                   f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" '
                   f'width="{w}" height="{h}" as="geometry" /></mxCell>')
    for cid, label, src, tgt, style, wps, lpos in edges:
        val = f"{NB}{label}{NB}" if label else ""
        inner = ""
        if wps:
            inner += ('<Array as="points">'
                      + "".join(f'<mxPoint x="{x}" y="{y}" />' for x, y in wps)
                      + "</Array>")
        if lpos is not None:
            inner += '<mxPoint as="offset" />'
        xattr = f' x="{lpos}"' if lpos is not None else ""
        if inner:
            geo = f'<mxGeometry{xattr} relative="1" as="geometry">{inner}</mxGeometry>'
        else:
            geo = f'<mxGeometry{xattr} relative="1" as="geometry" />'
        out.append(f'        <mxCell id="{cid}" value="{val}" style="{style}" '
                   f'edge="1" parent="1" source="{src}" target="{tgt}">{geo}</mxCell>')
    out += ['      </root>', '    </mxGraphModel>', '  </diagram>', '</mxfile>', '']
    open(path, "w", encoding="utf-8").write("\n".join(out))
    return path


# --- generic style, for the "without the skill" comparison files ---

GENERIC_BOX = ("rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;"
               "strokeColor=#6c8ebf;fontSize=11;")
GENERIC_CONTAINER = ("rounded=0;whiteSpace=wrap;html=1;fillColor=none;"
                     "strokeColor=#666666;verticalAlign=top;align=left;"
                     "spacingLeft=10;spacingTop=4;fontSize=12;")


def generic_edge(dashed=False, exit_=None, entry=None):
    s = "edgeStyle=orthogonalEdgeStyle;html=1;fontSize=11;"
    if exit_:
        s += f"exitX={exit_[0]};exitY={exit_[1]};exitPerimeter=0;"
    if entry:
        s += f"entryX={entry[0]};entryY={entry[1]};entryPerimeter=0;"
    if dashed:
        s += "dashed=1;"
    return s
