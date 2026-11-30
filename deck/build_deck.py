"""Build the HSE demand-forecasting deck as an editable .pptx (python-pptx).

Theme colors and fonts live in the deck's theme, so restyling in PowerPoint
(Design > Variants > Colors / Fonts) changes the whole deck.

Usage (from the repo root):
    python3 -m venv .venv && .venv/bin/pip install -r deck/requirements.txt
    .venv/bin/python deck/build_deck.py                # writes HSE_demand_forecasting.pptx
    .venv/bin/python deck/build_deck.py other.pptx     # or a custom path

Note: rebuilding overwrites the output file, including any edits made in PowerPoint.
"""
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

OUT = sys.argv[1] if len(sys.argv) > 1 else "HSE_demand_forecasting.pptx"

# ---------------------------------------------------------------- theme
COLORS = {
    "dk1": "1F2328", "lt1": "FFFFFF", "dk2": "1B2A41", "lt2": "EEF1F5",
    "accent1": "C8701E", "accent2": "2E7D6B", "accent3": "B3261E",
    "accent4": "5B6B82", "accent5": "8FA3BF", "accent6": "C9D3E0",
    "hlink": "1B5FAA", "folHlink": "6B4FA0",
}
HEAD_FONT, BODY_FONT = "Cambria", "Calibri"
BORDER = "D5DBE3"
DARK_CARD = "2A3D5C"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

theme_part = prs.slide_master.part.part_related_by(RT.THEME)
theme = etree.fromstring(theme_part.blob)
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
scheme = theme.find(f".//{{{A}}}clrScheme")
scheme.set("name", "HSE Forecast")
for name, hexval in COLORS.items():
    el = scheme.find(f"{{{A}}}{name}")
    for child in list(el):
        el.remove(child)
    etree.SubElement(el, f"{{{A}}}srgbClr", val=hexval)
fonts = theme.find(f".//{{{A}}}fontScheme")
fonts.set("name", "HSE Forecast")
fonts.find(f"{{{A}}}majorFont/{{{A}}}latin").set("typeface", HEAD_FONT)
fonts.find(f"{{{A}}}minorFont/{{{A}}}latin").set("typeface", BODY_FONT)
theme_part._blob = etree.tostring(theme, xml_declaration=True, encoding="UTF-8", standalone=True)

LAYOUT = prs.slide_layouts[5]  # "Title Only"
for ph in LAYOUT.placeholders:
    if ph.placeholder_format.type == PP_PLACEHOLDER.TITLE:
        ph.left, ph.top, ph.width, ph.height = Inches(0.6), Inches(0.38), Inches(12.13), Inches(0.75)
    else:  # date / footer / number placeholders: park them in the footer row
        ph.top, ph.height = Inches(6.95), Inches(0.35)

# ---------------------------------------------------------------- helpers
X0, W = 0.6, 12.13  # content left edge and width (inches)


def _bullet(p, kind):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(0.22)))
    pPr.set("indent", str(-Inches(0.22)))
    if kind == "num":
        etree.SubElement(pPr, qn("a:buFont"), typeface="+mj-lt")
        etree.SubElement(pPr, qn("a:buAutoNum"), type="arabicPeriod")
    else:
        etree.SubElement(pPr, qn("a:buFont"), typeface="Arial")
        etree.SubElement(pPr, qn("a:buChar"), char="•")


def fill_tf(tf, paras, size=14, color=T.TEXT_1, align=PP_ALIGN.LEFT, space=4):
    """paras: list of str or dict(t|runs, b, i, size, color, bullet, align, space)."""
    tf.word_wrap = True
    first = True
    for item in paras:
        if isinstance(item, str):
            item = {"t": item}
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = item.get("align", align)
        p.space_after = Pt(item.get("space", space))
        if item.get("bullet"):
            _bullet(p, item["bullet"])
        runs = item.get("runs") or [{"t": item["t"]}]
        for r in runs:
            run = p.add_run()
            run.text = r["t"]
            f = run.font
            f.size = Pt(r.get("size", item.get("size", size)))
            f.bold = r.get("b", item.get("b", False))
            f.italic = r.get("i", item.get("i", False))
            c = r.get("color", item.get("color", color))
            if isinstance(c, str):
                f.color.rgb = RGBColor.from_string(c)
            else:
                f.color.theme_color = c


def text(slide, x, y, w, h, paras, size=14, color=T.TEXT_1, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None, space=4):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    fill_tf(tf, paras, size, color, align, space)
    if name:
        tb.name = name
    return tb


def box(slide, x, y, w, h, paras, fill=T.BACKGROUND_2, size=12.5, color=T.TEXT_1,
        anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, name=None, pad=0.16, space=4):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = min(0.08, 0.12 / min(w, h))
    if isinstance(fill, str):
        shp.fill.solid()
        shp.fill.fore_color.rgb = RGBColor.from_string(fill)
    else:
        shp.fill.solid()
        shp.fill.fore_color.theme_color = fill
    shp.line.fill.background()
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = Inches(pad)
    tf.margin_top = tf.margin_bottom = Inches(pad * 0.8)
    tf.vertical_anchor = anchor
    fill_tf(tf, paras, size, color, align, space)
    if name:
        shp.name = name
    return shp


def num(n):
    """Amber reading-order number, used as the first run of a block heading."""
    return {"t": f"{n}  ", "b": True, "color": T.ACCENT_1}


def card(slide, x, y, w, h, title, items, size=12.5, fill=T.BACKGROUND_2, name=None, bullets=True, n=None):
    runs = ([num(n)] if n else []) + [{"t": title}]
    paras = [{"runs": runs, "b": True, "size": size + 1.5, "color": T.TEXT_2, "space": 6}]
    for it in items:
        if isinstance(it, str):
            it = {"t": it}
        if bullets and "bullet" not in it:
            it["bullet"] = "dot"
        paras.append(it)
    return box(slide, x, y, w, h, paras, fill=fill, size=size, name=name or title)


def stat(slide, x, y, w, h, number, label, dark=False, size=30, label_size=12):
    fill = T.TEXT_2 if dark else T.BACKGROUND_2
    nc = T.BACKGROUND_1 if dark else T.TEXT_2
    lc = T.BACKGROUND_1 if dark else T.TEXT_1
    return box(slide, x, y, w, h, [
        {"t": number, "b": True, "size": size, "color": nc, "space": 2},
        {"t": label, "size": label_size, "color": lc},
    ], fill=fill, anchor=MSO_ANCHOR.MIDDLE, name=f"Stat {number}")


def _cell_border(cell, color=BORDER):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        ln = etree.Element(qn(tag), w="9525" if tag == "a:lnB" else "0")
        if tag == "a:lnB":
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr"), val=color)
        else:
            etree.SubElement(ln, qn("a:noFill"))
        tcPr.insert(["a:lnL", "a:lnR", "a:lnT", "a:lnB"].index(tag), ln)


def table(slide, x, y, colw, rows, size=12, row_h=0.36, first_bold=True, highlight=(),
          name="Table", center_from=None):
    """rows[0] is the header. highlight: body row indexes (1-based) tinted."""
    nrows, ncols = len(rows), len(colw)
    gf = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(sum(colw)), Inches(row_h * nrows))
    gf.name = name
    tbl = gf.table
    tblPr = gf._element.graphic.graphicData.tbl.tblPr
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # No Style, No Grid
    tbl.first_row = True
    tbl.horz_banding = False
    for j, cw in enumerate(colw):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            header = i == 0
            hl = i in highlight
            cell.fill.solid()
            if header:
                cell.fill.fore_color.theme_color = T.TEXT_2
            elif hl:
                cell.fill.fore_color.theme_color = T.BACKGROUND_2
            else:
                cell.fill.fore_color.theme_color = T.BACKGROUND_1
            tf = cell.text_frame
            tf.word_wrap = True
            al = PP_ALIGN.CENTER if (center_from is not None and j >= center_from) else PP_ALIGN.LEFT
            item = val if isinstance(val, dict) else {"t": str(val)}
            item.setdefault("b", header or (first_bold and j == 0) or hl)
            item.setdefault("color", T.BACKGROUND_1 if header else T.TEXT_1)
            fill_tf(tf, [item], size=size, align=al, space=0)
            _cell_border(cell)
    return gf


def arrow(slide, x1, y1, x2, y2, color="8FA3BF"):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(1.5)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle")
    return c


def footer(slide, dark=False):
    col = T.ACCENT_5 if dark else T.ACCENT_4
    text(slide, X0, 7.0, 8, 0.3, [{"t": "HSE Data Science Case · Challenge 2 · Demand forecasting", "size": 10, "color": col}],
         name="Footer")
    tb = text(slide, 11.73, 7.0, 1.0, 0.3, [{"t": "", "size": 10, "color": col, "align": PP_ALIGN.RIGHT}], name="Slide number")
    p = tb.text_frame.paragraphs[0]._p
    for r in p.findall(qn("a:r")):
        p.remove(r)
    fld = etree.SubElement(p, qn("a:fld"), id="{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}", type="slidenum")
    rpr = etree.SubElement(fld, qn("a:rPr"), lang="en-GB", sz="1000")
    sf = etree.SubElement(rpr, qn("a:solidFill"))
    etree.SubElement(sf, qn("a:schemeClr"), val="accent5" if dark else "accent4")
    t = etree.SubElement(fld, qn("a:t"))
    t.text = "‹#›"
    endp = p.find(qn("a:endParaRPr"))
    if endp is not None:
        p.remove(endp)
        p.append(endp)


def new_slide(title, headline=None, notes="", dark=False):
    s = prs.slides.add_slide(LAYOUT)
    if dark:
        s.background.fill.solid()
        s.background.fill.fore_color.theme_color = T.TEXT_2
    tph = s.shapes.title
    tph.text_frame.text = title
    p = tph.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    f = p.runs[0].font
    f.size, f.bold = Pt(30), True
    f.color.theme_color = T.BACKGROUND_1 if dark else T.TEXT_2
    tph.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    tph.text_frame.margin_left = 0
    if headline:
        text(s, X0, 1.18, W, 0.5, [{"t": headline, "i": True, "size": 16,
                                     "color": T.ACCENT_6 if dark else T.ACCENT_4}], name="Headline")
    s.notes_slide.notes_text_frame.text = notes.strip()
    footer(s, dark)
    return s


def label(slide, x, y, w, t, dark=False, n=None):
    runs = ([num(n)] if n else []) + [{"t": t}]
    return text(slide, x, y, w, 0.3, [{"runs": runs, "b": True, "size": 13,
                                         "color": T.ACCENT_6 if dark else T.TEXT_2}], name=f"Label {t[:20]}")


# ================================================================ slides
# 1 — Title
s = prs.slides.add_slide(LAYOUT)
s.background.fill.solid()
s.background.fill.fore_color.theme_color = T.TEXT_2
tph = s.shapes.title
tph.left, tph.top, tph.width, tph.height = Inches(X0), Inches(2.0), Inches(11.0), Inches(1.6)
tph.text_frame.text = "Demand forecasting for a European digital-entertainment retailer"
tph.text_frame.word_wrap = True
tph.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
tph.text_frame.margin_left = 0
p = tph.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
p.runs[0].font.size, p.runs[0].font.bold = Pt(40), True
p.runs[0].font.color.theme_color = T.BACKGROUND_1
text(s, X0, 3.8, 11, 0.5, [{"t": "HSE Data Science Technical Case · Challenge 2", "size": 20, "color": T.ACCENT_6}])
text(s, X0, 4.3, 11, 0.4, [{"t": "Rajinder Singh", "size": 16, "color": T.ACCENT_5}])
box(s, X0, 5.35, 7.6, 0.85, [{"runs": [
    {"t": "Don't replace the planners. ", "b": True, "color": T.BACKGROUND_1},
    {"t": "Replace the spreadsheet.", "b": True, "color": T.ACCENT_1}], "size": 20}],
    fill=DARK_CARD, anchor=MSO_ANCHOR.MIDDLE, name="Thesis")
s.notes_slide.notes_text_frame.text = (
    "Open with the thesis: automate the routine forecasting, keep human judgement for the cases that need it, and measure both.\n"
    "Say once: all numbers are illustrative, invented to show the reasoning; the first two weeks of the project would replace them with real ones.")

# 2 — Agenda
s = new_slide("The full lifecycle, one slide per stage",
              "Every stage from the brief, built around one buying decision and four example products",
              notes="""
Use the brief's own list of lifecycle stages as the agenda, so the panel can tick every stage off.
Why Challenge 2: at Zooplus I owned the outbound customer-demand forecast for 25+ countries and the four-month plan built on it with Sales, Marketing, Purchasing and Category Management. I was also the business stakeholder for the inbound SKU forecast. I've been both the builder and the stakeholder, and this case is about winning over the stakeholders of a strong manual process.
""")
table(s, X0, 1.9, [0.55, 4.6, 2.75], [
    ["#", "Slide", "Lifecycle stage"],
    ["1", "The business and how it plans today", "Context"],
    ["2", "The decision we forecast for", "Problem framing"],
    ["3", "Data: what we use, and two traps", "Data and EDA"],
    ["4", "Features: what the model sees", "Features"],
    ["5", "Model: start simple, earn complexity", "Modelling"],
    ["6", "Planners in control, and measured", "Modelling: human loop"],
    ["7", "How we know it works", "Validation and metrics"],
    ["8", "Running it every week", "Production and monitoring"],
    ["9", "Risks and trade-offs", "Risks and trade-offs"],
    ["10", "The first 90 days", "Rollout"],
], size=13, row_h=0.42, first_bold=False, name="Agenda")
card(s, 8.85, 1.9, 3.88, 2.15, "Why I chose this challenge", [
    "I owned a 25+ country customer-demand forecast and the cross-team plan built on it",
    "I was the business stakeholder of a SKU-level forecast",
    "Half modelling, half earning trust",
], size=12.5)
box(s, 8.85, 4.3, 3.88, 1.2, [
    {"t": "All numbers are illustrative.", "b": True, "size": 13, "color": T.TEXT_2},
    {"t": "Invented to show the reasoning; the first two weeks of the project replace them with real ones.", "size": 12.5},
], name="Illustrative note")

# 3 — The business
s = new_slide("The business and how it plans today",
              "A strong manual process, run by people who know things before any system does",
              notes="""
Company (assumed shape): European retailer of computer parts, peripherals, accessories, video games and consoles. About 15 countries, 30 categories, 300,000 products, so about 450 category x country series. Hundreds of thousands of customers, some loyal and frequent, many new or occasional. Frequent promotions, several channels, streamer partnerships.

Planning today: weekly, in spreadsheets, about one full working day. History plus assumptions from Sales (targets, large orders), Marketing (promotions, campaigns, streamer deals, often known days ahead and in someone's inbox), Purchasing (lead times, allocations, minimum orders), Category Management (launches, delistings, successors). It performs well and the team is proud of it. It is also unmeasured, hard to scale to new countries, and depends on who is in the room.

Defend it:
- Why category level? One working day is 28,800 seconds. Across 300,000 products that's 0.1 seconds each; across 450 series about 1 minute each. Today's process can only be at category level.
- Why 8-12 weeks? About 8 weeks supplier lead time plus about 2 weeks until the next order review. Next week's stock is already on a ship.
- Finance using the forecast for budget is an assumption to confirm in week 1.
""")
stw = (W - 0.9) / 4
for k, (n, l) in enumerate([("~15", "countries"), ("~300k", "products"),
                            ("~450", "category × country series"), ("1 day", "per weekly forecast cycle, in spreadsheets")]):
    stat(s, X0 + k * (stw + 0.3), 2.1, stw, 0.92, n, l, dark=(k == 3), size=24)
label(s, X0, 1.72, 6, "The company at a glance", n=1)
table(s, X0, 3.25, [2.2, 0.95, 2.0, 2.65], [
    [{"runs": [num(2), {"t": "Example"}]}, "Normal week", "Price / margin", "What makes it hard"],
    ["Gaming Headsets × DE", "2,000", "€80 / €20", "35% sold on promotion; streamer spikes"],
    ["Consoles × DE", "5,000", "€500 / €30 + €30 on games", "Shortages hide real demand"],
    ["Annual football game", "10,000", "€70 / €12", "Collapses to ~1,500 when next edition launches"],
    ["Collector's Editions × AT", "50", "€150 / €40", "Tiny, lumpy volume"],
], size=12, row_h=0.46, name="Products")
card(s, 8.6, 3.25, 4.13, 2.25, "How planning works today", [
    "Sales history + assumptions from Sales, Marketing, Purchasing, Category Mgmt",
    "Streamer and influencer news arrives late, often by email",
    "Performs well, but unmeasured, hard to scale, and depends on who's in the room",
], size=12, n=3)
label(s, X0, 5.68, 6, "Decisions the forecast drives", n=4)
for k, (t1, t2) in enumerate([("Buy from suppliers", "8–12 weeks ahead · v1 target"),
                              ("Stock for planned promotions", "4–10 weeks ahead"),
                              ("Launch buys, clearing old editions", "8–16 weeks ahead"),
                              ("Allocation when supply is short", "8–12 weeks ahead")]):
    dark = k == 0
    box(s, X0 + k * (stw + 0.3), 6.02, stw, 0.82, [
        {"t": t1, "b": True, "size": 13, "color": T.BACKGROUND_1 if dark else T.TEXT_2, "space": 1},
        {"t": t2, "size": 11.5, "color": T.BACKGROUND_1 if dark else T.TEXT_1}],
        fill=T.ACCENT_1 if dark else T.BACKGROUND_2, anchor=MSO_ANCHOR.MIDDLE, name=f"Decision {k + 1}", pad=0.12)

# 4 — Problem framing
s = new_slide("Problem framing: the decision, not the prediction",
              "Forecast what customers will want 8–12 weeks ahead, per category × country × week, as a range",
              notes="""
The forecast supports one decision: how much to commit to buying, 8-12 weeks ahead, per category and country.

Three numbers people mix up (Headsets DE, week 46): forecast 2,400 (what customers will probably want), plan 2,100 (supplier can only deliver 2,100), target 3,000 (what Sales would like). If the forecast is quietly set to the target, we buy about 600 extra headsets x EUR 60 cost = about EUR 36,000 of stock that ends up discounted.

Key assumptions (each changes settings, not the design; each checked in week 1): main user is Purchasing; cycle is weekly; manual accuracy isn't formally measured; history is distorted by stock-outs; late, siloed events really move demand; most orders are linked to a customer ID.

Defend it:
- Why not just maximise accuracy? A forecast 10% more accurate that nobody uses is worth EUR 0. Adoption is the real constraint.
- What if the assumptions are wrong? If they forecast top products by hand, v1 becomes category + top products, same architecture. Longer lead times extend the horizon. Only settings change.
""")
label(s, X0, 1.85, 6.0, "Three numbers people mix up · Headsets DE, week 46", n=1)
cw = (6.0 - 0.4) / 3
for k, (n, t1, t2) in enumerate([("2,400", "Forecast", "What customers will want"),
                                 ("2,100", "Plan", "What suppliers can deliver"),
                                 ("3,000", "Target", "What Sales would like")]):
    dark = k == 0
    box(s, X0 + k * (cw + 0.2), 2.22, cw, 1.3, [
        {"t": t1, "b": True, "size": 13, "color": T.ACCENT_6 if dark else T.ACCENT_4, "space": 0},
        {"t": n, "b": True, "size": 28, "color": T.BACKGROUND_1 if dark else T.TEXT_2, "space": 0},
        {"t": t2, "size": 11.5, "color": T.BACKGROUND_1 if dark else T.TEXT_1}],
        fill=T.TEXT_2 if dark else T.BACKGROUND_2, anchor=MSO_ANCHOR.MIDDLE, name=f"{t1} number", pad=0.14)
text(s, X0, 3.68, 6.0, 0.5, [{"runs": [
    {"t": "Forecast set to the target → ", "size": 13},
    {"t": "~600 extra × €60 ≈ €36,000", "b": True, "size": 13, "color": T.ACCENT_3},
    {"t": " of stock to discount. The three stay separate.", "size": 13}]}])
card(s, X0, 4.35, 6.0, 2.5, "Scope", [
    {"runs": [{"t": "v1: ", "b": True}, {"t": "category × country × week, 8–12 weeks ahead, with a range"}]},
    {"runs": [{"t": "Phase 2: ", "b": True}, {"t": "individual products, adding up to v1"}]},
    {"runs": [{"t": "Not in scope: ", "b": True}, {"t": "pricing (Challenge 3), automatic orders, replacing the planning meeting"}]},
    {"runs": [{"t": "Why category: ", "b": True}, {"t": "1 working day ÷ 450 series ≈ 1 minute each; ÷ 300,000 products ≈ 0.1 seconds"}]},
    {"runs": [{"t": "Why 8–12 weeks: ", "b": True}, {"t": "~8 weeks supplier lead time + ~2 weeks to the next order review"}]},
], size=12, n=2)
label(s, 6.95, 1.85, 5.78, "The brief's four words, made measurable", n=3)
table(s, 6.95, 2.22, [1.35, 2.68, 1.75], [
    ["Brief says", "Measured as", "Target"],
    ["Faster", "Planner hours per cycle", "8 → under 2"],
    ["Scalable", "Planner hours per extra country", "~0"],
    ["Easier to evaluate", "Share of forecasts stored and scored", "100%, model and human"],
    ["Trustworthy", "Can a planner explain every number?", "Every number has a “why it moved”"],
], size=12, row_h=0.44, name="Four words")
box(s, 6.95, 4.82, 5.78, 2.03, [
    {"runs": [num(4), {"t": "The thesis in numbers", "color": T.ACCENT_6}], "b": True, "size": 14, "space": 6},
    {"runs": [{"t": "~400", "b": True, "color": T.ACCENT_1}, {"t": " of 450 series are business as usual in a typical week → the model"}], "color": T.BACKGROUND_1, "bullet": "dot"},
    {"runs": [{"t": "~50", "b": True, "color": T.ACCENT_1}, {"t": " have a launch, big promotion or streamer event → the planners"}], "color": T.BACKGROUND_1, "bullet": "dot"},
    {"runs": [{"t": "8 → under 2", "b": True, "color": T.ACCENT_1}, {"t": " planner hours per cycle, spent where judgement matters"}], "color": T.BACKGROUND_1, "bullet": "dot"},
], fill=T.TEXT_2, size=13, name="Thesis in numbers")

# 5 — Data
s = new_slide("Data: what we use, and two traps",
              "Sort every input by what it is, correct history for empty shelves, and never use what we didn't know on forecast day",
              notes="""
Trap 1, empty shelves hide demand: Consoles DE sold 2,000 in a week with stock only 40% of the time, so about 5,000 real demand. Learn from 2,000 and we re-order 2,000 and run out again: about EUR 180k lost margin a week.
What I've seen work in production (inbound SKU forecast, where I was business stakeholder): models fed exponentially smoothed demand, not raw sales. Short stock-outs only dent the series; dead products fade to zero by themselves. Where it breaks: a long shortage. After 6 weeks out of stock it says 1,310 when customers want 5,000. My extension: freeze the smoothed value while out of stock; correct partly-in-stock weeks by sales / in-stock rate; let lifecycle status, not zeros, decide when demand ends.

Trap 2, timing: forecast made Sunday; Marketing hears Wednesday that a streamer features our headsets Friday. That is a planner override with a reason code ("+800, streamer tier A, week 47"), not a model input. Otherwise backtests look better than reality can ever be.

Input contract example, promotion calendar: owner Marketing; structured fields (type, depth, who pays); locked Thursday for Sunday's run; if missing, no promotion assumed and the series is flagged for review.

Data asks to data engineering, in priority order: stock-out history, structured promotion calendar, launch calendar feed, streamer register, web traffic and search, override log with reasons.

Defend it:
- Why not throw every column in? Hard to explain, and easy to leak information we wouldn't have had.
- Stock-out flags unreliable? Fall back to plain smoothing plus planner flags, and make fixing the flag data request number 1.
""")
table(s, X0, 1.85, [1.3, 2.85, 1.85], [
    [{"runs": [num(1), {"t": "Kind"}]}, "Examples", "Used as"],
    ["Signal", "Orders, searches, wishlists, pre-orders", "Target, leading signals"],
    ["Driver", "Promotions, price, launches, streamers", "Features, if known in time"],
    ["Constraint", "Stock-outs, supplier allocations", "Correct history; shape the plan"],
    ["Context", "Holidays, Black Friday, competitor prices", "Features"],
], size=12, row_h=0.44, name="Four kinds of input")
card(s, X0, 4.3, 6.0, 2.55, "Trap 1 · Empty shelves hide demand", [
    {"runs": [{"t": "Consoles DE sold 2,000 while in stock 40% of the time → "}, {"t": "~5,000 real demand", "b": True}]},
    "Learn from 2,000 → re-order 2,000 → run out again (~€180k margin lost a week)",
    "From production: forecast on smoothed demand (a running weighted average), so a short stock-out only dents it",
    "But 6 weeks of zeros decay 5,000 → 1,310. Fix: freeze, i.e. keep the last value while out of stock",
], size=12, n=2)
card(s, 6.95, 1.85, 5.78, 1.4, "Trap 2 · Not known on forecast day = not a model input", [
    "Streamer confirmed Wednesday for Friday → planner override with a reason code",
    "In the backtest it would make the model look better than it can ever be",
], size=12, n=3)
qw = (5.78 - 0.2) / 2
card(s, 6.95, 3.4, qw, 2.0, "Team input contracts", [
    "Each input has an owner, format, deadline and a default if missing",
    "e.g. promotions: Marketing, locked Thursday; missing → series flagged",
], size=12, n=4)
card(s, 6.95 + qw + 0.2, 3.4, qw, 2.0, "Diverse customers", [
    "Headsets DE: ~1,200 of 2,000 a week are repeat; most Black Friday extra is new",
    "Same promotion lifts more where customers are new → model input + drift check",
], size=12, n=5)
card(s, 6.95, 5.55, 5.78, 1.3, "EDA that scales: a profile per series", [
    "Stock-outs, promotion share, peak share, demand pattern, difficulty",
    "25 high-value volatile series → planner focus; 100 predictable → untouched",
], size=12, n=6)

# 6 — Features
s = new_slide("Features: what the model actually sees",
              "About 15 feature groups, each known on forecast day and explainable in the planning meeting",
              notes="""
Example: Headsets DE, forecasting week 46 from the Sunday of week 36, 10 weeks ahead.

Defend it:
- Leading signals? Cheap and timely, but many only help 1-4 weeks out. Kept only if they help at 8-12 weeks.
- Why not hundreds of auto-generated lags? Useful at product level later, with leakage tests. In v1 they cost explainability for little gain.
- Customer-mix features are aggregates computed upstream by data engineering: counts and shares per category x country x week, never individual customers.
""")
table(s, X0, 1.85, [1.45, 3.75, 1.2, 1.75], [
    [{"runs": [num(1), {"t": "Group"}]}, "Example feature · Headsets DE, 10 weeks ahead", "Value", "Known on the day?"],
    ["History", "Same week last year; last 13 weeks, stock-out corrected", "2,250; 2,000", "Yes"],
    ["Calendar", "Weeks to Black Friday; German holidays", "2; 0", "Yes"],
    ["Promotion", "Planned? Depth? Supplier-funded?", "Yes, 20%", "If on calendar in time"],
    ["Price", "Planned price vs last 8 weeks; vs competitors", "−20%; +5%", "Yes; last known"],
    ["Lifecycle", "Sales share of products < 12 weeks old", "30%", "Yes"],
    ["Events", "Registered streamer events", "1 large", "If registered in time"],
    ["Customer mix", "Repeat vs new share; loyal pre-orders", "60% repeat; 140 pre-orders", "Yes, as aggregates"],
    ["Leading signals", "Searches and page views vs last year", "+12%", "Yes, with a lag"],
], size=12, row_h=0.43, name="Features")
box(s, X0, 5.95, 8.15, 0.9, [{"runs": [
    num(2), {"t": "Deliberately not a feature: current stock. ", "b": True, "color": T.TEXT_2},
    {"t": "It corrects past sales and shapes the plan; it doesn't predict what customers want."}]}],
    size=12.5, anchor=MSO_ANCHOR.MIDDLE, name="Not a feature")
card(s, 9.05, 1.85, 3.68, 5.0, "Five rules", [
    {"runs": [{"t": "Known on the day. ", "b": True}, {"t": "Every feature has an as-of date; the replay test enforces it"}], "bullet": "num", "space": 8},
    {"runs": [{"t": "Few and explainable. ", "b": True}, {"t": "They power “why it moved”"}], "bullet": "num", "space": 8},
    {"runs": [{"t": "Same for every series. ", "b": True}, {"t": "That's what scales to new countries"}], "bullet": "num", "space": 8},
    {"runs": [{"t": "Distance matters. ", "b": True}, {"t": "10 weeks ahead, “last 4 weeks” is already 10 weeks old"}], "bullet": "num", "space": 8},
    {"runs": [{"t": "Planners suggest, the backtest decides. ", "b": True}, {"t": "Kept only if it improves the replay test"}], "bullet": "num", "space": 8},
], size=12.5, n=3)

# 7 — Model
s = new_slide("Model: start simple, earn complexity",
              "A ladder of models; each step must beat the one below, and the bar that matters is today's manual forecast",
              notes="""
Model per series, from production: on the SKU forecast I worked with, each SKU used whichever model had the lowest error over the last 8-12 weeks. Simple, automatic, explainable. Weaknesses: lucky winners (18% vs 19% is noise) and flip-flopping (300 -> 360 -> 305). Fixes: blend models weighted by recent accuracy (0.37 x 300 + 0.35 x 360 + 0.28 x 330 = about 330); switch only on a clear, repeated win; score at 8-12 weeks ahead; choose by demand-pattern group for slow sellers.

Promotions: headset promotion weeks sell 3,000 vs 2,000, which looks like +50%. But they fall on Black Friday, when sales would be about 2,600 anyway, so the real effect is about +15%.
Launches: last two football editions sold 40,000 and 46,000 in launch week; pre-orders +10% -> about 47,000-50,000, wide range.
Streamers: past events +5%, +120%, +10%. The +120% coincided with a launch, so use a cautious ~+15% with a wide range; planners override the exceptional ones.

Next rungs (phase 2): separate forecasts for repeat and new customers (Black Friday: 1,300 narrow + 1,300 wide = 2,600); product level with intermittent-demand methods for the long tail.

Defend it:
- Why not deep learning? 450 series x a few years is small data. If a foundation model wins the replay test with our drivers, it earns its rung.
- Isn't the promotion effect causal, i.e. Challenge 3? Partly. v1 controls for season in a regression; proper experiments come later.
""")
label(s, X0, 1.85, 6.0, "The ladder · error 10 weeks ahead", n=1)
table(s, X0, 2.2, [0.6, 4.2, 1.2], [
    ["Step", "Model", "Error"],
    ["0", "Same week last year", "22%"],
    ["1", "Smoothed trend + seasonality", "18%"],
    ["2", "Regression with promotions, price, holidays, lifecycle", "13%"],
    ["3", "Machine learning across all 450 series (gradient boosting)", "12%"],
    ["★", "Today's manual forecast", "14%"],
], size=12, row_h=0.38, first_bold=False, highlight=(5,), name="Ladder", center_from=2)
label(s, X0, 4.62, 6.0, "The average hides the story", n=2)
table(s, X0, 4.97, [1.45, 1.0, 1.0, 2.55], [
    ["Week type", "Manual", "Model", "Meaning"],
    ["Normal", "13%", "10%", "Model does these"],
    ["Promotion", "15%", "20%", "Planners know more → capture it"],
    ["Launch", "30%", "35%", "Both struggle → wide range + review"],
], size=12, row_h=0.38, name="By week type")
card(s, 6.95, 1.85, 5.78, 1.55, "Model per series: from production, improved", [
    "Used: each product took its best model over the last 8–12 weeks",
    "Fixes: accuracy-weighted blend, switch only on clear repeated wins, score at 8–12 weeks",
    "Slow sellers: choose by demand-pattern group",
], size=12, n=3)
card(s, 6.95, 3.52, 5.78, 1.95, "Events", [
    {"runs": [{"t": "Promotions: ", "b": True}, {"t": "+50% apparent, ~+15% real. They run in Black Friday weeks, when sales are high anyway: 3,000 vs 2,600 expected"}]},
    {"runs": [{"t": "Launches: ", "b": True}, {"t": "similar past launches + this year's pre-orders"}]},
    {"runs": [{"t": "Streamers: ", "b": True}, {"t": "cautious ~+15%, wide range; planners override"}]},
], size=12, n=4)
card(s, 6.95, 5.59, 5.78, 1.26, "Output", [
    "A range: likely 2,400; 8 in 10 chance 1,900–3,100",
    "Category forecasts add up to country totals (reconciliation)",
    "An LLM structures streamer emails; it doesn't forecast",
], size=12, n=5)

# 8 — Planners in control
s = new_slide("Planners in control, and it's measured",
              "Planners know things early that no system knows. Capture it, and measure whether it helps",
              notes="""
"Why it moved" prevents double counting: without it, a planner who knows about the promotion adds +30% on top -> 3,120. The promotion is already in the 2,400. That's about 700 surplus headsets, about EUR 42,000.

Forecast Value Added turns "model vs planners" from a political argument into a factual one. The same scoring applies to each team's inputs: the streamer rule of thumb (+45%) is about +7% once the launch-week outlier is removed. Each team gets its own scorecard back.

Defend it:
- Planners override everything? Measure whether it helps. If yes, the model is missing information. If no, check the screen: high override rates often mean the output isn't usable.
- Planners never override? Also a risk: context stops flowing. Track override rate; require sign-off on exceptions.
- Sales wants the forecast to match the target? Forecast, plan and target stay separate; bias is measured per team.
""")
for k, (t1, t2) in enumerate([("Sunday", "Model forecasts every series, with “why it moved”"),
                              ("Monday", "Planners review ~50 exceptions; override with a reason code"),
                              ("Planning meeting", "Only big changes and big disagreements"),
                              ("Stored and scored", "Model number and planner number, both kept")]):
    box(s, X0 + k * (stw + 0.3), 2.12, stw, 1.0, [
        {"t": t1, "b": True, "color": T.TEXT_2, "size": 14, "space": 3},
        {"t": t2, "size": 12}], name=f"Step {k + 1}", pad=0.14)
    if k < 3:
        arrow(s, X0 + (k + 1) * stw + k * 0.3 + 0.04, 2.62, X0 + (k + 1) * (stw + 0.3) - 0.04, 2.62)
label(s, X0, 1.75, 8, "The weekly routine", n=1)
label(s, X0, 3.35, 8, "Why it moved · Headsets DE, week 46", n=2)
table(s, X0, 3.7, [2.0] * 5 + [2.13], [
    ["Baseline", "Pre-Black Friday", "20% promotion", "Stock-out correction", "Competitor prices", "Forecast"],
    [{"t": "2,000", "b": False}, "+200", "+300", "+100", "−200", {"t": "2,400", "b": True}],
], size=13, row_h=0.4, first_bold=False, name="Why it moved", center_from=0)
label(s, 6.55, 4.75, 6.18, "Does the human touch add value? (Forecast Value Added)", n=4)
table(s, 6.55, 5.1, [1.75, 1.05, 1.45, 1.93], [
    ["Segment", "Model", "After override", "Verdict"],
    ["Launch weeks", "35%", "22%", "Keep human review"],
    ["Streamer weeks", "28%", "18%", "Capture data earlier"],
    ["Normal weeks", "10%", "11%", "Stop spending time here"],
], size=12, row_h=0.42, name="FVA")
box(s, X0, 4.75, 5.65, 2.1, [
    {"runs": [num(3), {"t": "The double-count trap", "color": T.ACCENT_6}], "b": True, "size": 14, "space": 6},
    {"t": "A planner who knows about the promotion adds +30% → 3,120. It's already in the 2,400.", "color": T.BACKGROUND_1, "space": 8},
    {"runs": [{"t": "~700 surplus headsets ≈ ", "color": T.BACKGROUND_1}, {"t": "€42,000", "b": True, "color": T.ACCENT_1}], "space": 8},
    {"t": "“Why it moved” shows the promotion is already in, so nobody adds it twice.", "i": True, "color": T.ACCENT_6},
], fill=T.TEXT_2, size=13, name="Double count")

# 9 — Validation and metrics
s = new_slide("How we know it works: validation and metrics",
              "Test it as it will be used: 8–12 weeks ahead, only with what we knew then, against the planners. Count money, not just error",
              notes="""
Replay history (rolling-origin backtest): random shuffling of weeks would leak the future and flatter the model.

Metric example: Headsets DE actual 2,000 forecast 2,200 (200 off, 10%); Collector's AT actual 50 forecast 100 (50 off, 100%); Consoles DE actual 5,000 forecast 4,500 (500 off, 10%). MAPE = (10+100+10)/3 = 40%. WAPE = 750 / 7,050 = about 11%. Bias = +200 + 50 - 500 = -250: we under-forecast, mainly consoles. A consistent lean costs more than random error.

Buying level: chance of not running out = cost of missing / (cost of missing + cost of extra). Consoles 60/65 = 92%; game 12/27 = 44%. That's why the forecast is a range.

What we report: WAPE, bias, skill vs same week last year (MASE), FVA vs planners, range coverage, all by country, category, promotion and launch weeks; business: stock-outs, leftover stock, planner hours.

Defend it:
- Overfitting the backtest? Untouched final hold-out, limited tuning, simple models. Gains that appear only after heavy tuning aren't trusted.
- How do you show business value? Simulate the ordering rule on backtest forecasts: lost margin + leftover stock, model vs manual. And roll out by category, comparing with categories not yet switched, not before vs after.
""")
card(s, X0, 1.85, 6.0, 1.25, "Replay history", n=1, items=[
    {"t": "Pretend it's 1 March 2024: data up to then only, forecast weeks 8–12, compare. Move a week, repeat for two years → ~100 real buying decisions"},
], size=12, bullets=False)
label(s, X0, 3.25, 6.0, "Score at the distance we buy", n=2)
table(s, X0, 3.6, [2.0, 2.0, 2.0], [
    ["", "1 week ahead", "10 weeks ahead"],
    ["Model A", "8%", "25%"],
    ["Model B", "12%", "15%"],
], size=12, row_h=0.36, name="Horizon", center_from=1)
text(s, X0, 4.75, 6.0, 0.3, [{"runs": [{"t": "A dashboard picks A. ", "size": 12.5}, {"t": "Purchasing needs B: it orders 8–12 weeks out.", "b": True, "size": 12.5, "color": T.TEXT_2}]}])
card(s, X0, 5.2, 6.0, 1.65, "Pass/fail gates, agreed before the trial", n=3, items=[
    "≥ 70% of series at least as good as manual; no country more than 5% worse",
    "“8 in 10” ranges contain 75–85% of actuals",
    "No increase in stock-outs during the trial",
], size=12)
label(s, 6.95, 1.85, 5.78, "Pick the metric that matches the money", n=4)
table(s, 6.95, 2.2, [1.8, 1.0, 1.05, 0.98, 0.95], [
    ["Series, one week", "Actual", "Forecast", "Units off", "% off"],
    ["Headsets DE", "2,000", "2,200", "200", "10%"],
    ["Collector's AT", "50", "100", "50", "100%"],
    ["Consoles DE", "5,000", "4,500", "500", "10%"],
], size=11.5, row_h=0.33, name="Metric example", center_from=1)
text(s, 6.95, 3.62, 5.78, 0.75, [
    {"runs": [{"t": "Average % (MAPE): ", "b": True}, {"t": "(10 + 100 + 10) ÷ 3 = 40%, driven by 50 units"}], "space": 1},
    {"runs": [{"t": "Units off ÷ sold (WAPE): ", "b": True}, {"t": "750 ÷ 7,050 ≈ 11%, matches reality"}], "space": 1},
    {"runs": [{"t": "Bias: ", "b": True}, {"t": "+200 + 50 − 500 = −250, we under-forecast"}]},
], size=12)
label(s, 6.95, 4.5, 5.78, "Under- and over-buying don't cost the same", n=5)
table(s, 6.95, 4.85, [2.2, 1.79, 1.79], [
    ["", "Consoles", "Football game"],
    ["Missing one unit", "€60", "€12"],
    ["One unit too many", "€5", "€15"],
    ["Buy enough to not run out", "92% of the time", "44% of the time"],
], size=11.5, row_h=0.31, name="Cost asymmetry", center_from=1)
text(s, 6.95, 6.2, 5.78, 0.6, [{"runs": [{"t": "Rule: ", "b": True},
    {"t": "missing ÷ (missing + extra). Consoles 60 ÷ 65 = 92%; game 12 ÷ 27 = 44%. That's why the forecast is a range."}]}], size=11.5)

# 10 — Production and monitoring
s = new_slide("Running it every week: production and monitoring",
              "A weekly batch that is reproducible, stops rather than publishes bad numbers, and has a response for every alert",
              notes="""
When things go wrong: stock-out feed 3 days late -> run stops, last good forecast published with a warning. Category split -> categories versioned, history re-mapped. New console generation -> retrain, widen ranges, mandatory planner review. "Why did we buy 3,000 in March?" -> every forecast stored with data, model version and overrides, so it can be replayed.

Data drift: inputs compared with the same week last year. Promotion depth 15% -> 40% in March: strategy change or a units bug? Drift is a question; error is the answer.

Error on two clocks: the true score (8-12 weeks ahead) arrives 10 weeks late, so the 1-week error is the early warning. Each series against its own normal: Collector's AT normally 60%, Headsets 12%.

League table: Consoles DE 18% error, -12% bias, about EUR 36,000 a week -> root cause, exception list. Football game at launch 20%, +15%, about EUR 22,500. Collector's AT 60%, +40%, about EUR 800: worst %, lowest priority. Best series (Keyboards & Mice DE, 6%) -> auto-approve, which is how planner time drops.

Improvement loop: if streamer overrides beat the model by 10 points for two quarters, that's the business case for the streamer register.

Defend it:
- Why not real-time? No decision needs it; more cost and failure points.
- Pipeline fails on forecast day? Last good forecast + simple fallback, with a visible warning. Never silently degraded numbers.
""")
steps = ["Warehouse", "Data checks", "Features", "Models", "Forecast + why", "Planner screen"]
fw = (W - 5 * 0.35) / 6
for k, st in enumerate(steps):
    dark = k == 1
    box(s, X0 + k * (fw + 0.35), 2.12, fw, 0.55, [{"t": st, "b": True, "size": 12.5,
                                                   "color": T.BACKGROUND_1 if dark else T.TEXT_2, "align": PP_ALIGN.CENTER}],
        fill=T.TEXT_2 if dark else T.BACKGROUND_2, anchor=MSO_ANCHOR.MIDDLE, name=f"Flow {st}", pad=0.08)
    if k < 5:
        arrow(s, X0 + (k + 1) * fw + k * 0.35 + 0.04, 2.395, X0 + (k + 1) * (fw + 0.35) - 0.04, 2.395)
label(s, X0, 1.75, 8, "The weekly flow", n=1)
mw = (7.85 - 0.3) / 2
card(s, X0, 2.9, mw, 1.95, "Data drift", n=2, items=[
    "Compared with the same week last year, so Black Friday isn't an alarm",
    "Drift alone → investigate. Drift + rising error → act",
    "Customer mix too: new-customer share 30% → 50% → widen ranges",
], size=12)
card(s, X0 + mw + 0.3, 2.9, mw, 1.95, "Error, on two clocks", n=3, items=[
    "1-week error is the early warning; 8–12-week error is the true score",
    "Each series against its own normal",
    "Alert at 1.5× normal for 3 weeks, or bias beyond ±5% for 4",
], size=12)
card(s, X0, 5.0, mw, 1.85, "League table, ranked by €", n=4, items=[
    "Consoles DE: 12% short ≈ €36k a week → top",
    "Collector's AT: worst %, ≈ €800 → last",
    "Best series → auto-approve, saving planner time",
], size=12)
card(s, X0 + mw + 0.3, 5.0, mw, 1.85, "Business outcomes", n=5, items=[
    "Every error priced in €",
    "If lower-error series don't have fewer stock-outs, the problem is ordering or supply",
    "Each stock-out traced: delivered 3,000 of 5,000 → supply, not model",
], size=12)
card(s, 8.75, 2.9, 3.98, 3.95, "Run it safely", n=6, items=[
    "Bad data → run stops; last good forecast published with a warning",
    "Every forecast stored with its data and model version",
    "Retrain: blend weekly · parameters monthly · features quarterly",
    "New version only if it beats the current one; auto-rollback",
    "Scheduler, warehouse tables, model registry; planner screen in BI",
    "Aggregated data only",
], size=12)

# 11 — Risks and trade-offs
s = new_slide("Risks and trade-offs",
              "The biggest risk is adoption, not accuracy. A model 10% better that's ignored is worth zero",
              notes="""
Defend it:
- What if planners are simply better? In some segments they will be (launches, key relationships). That tells us where the model is missing information. The goal is to be better on the bulk and free their time for the cases where judgement matters.
- When would you stop the project? If after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, the scope or data is wrong. Re-scope to where it works.
""")
table(s, X0, 1.85, [2.95, 4.9], [
    [{"runs": [num(1), {"t": "Risk"}]}, "Mitigation"],
    ["Planners ignore it", "Co-design; side-by-side first; “why it moved”; scored overrides"],
    ["Teams stop feeding inputs", "Input contracts; one-click AI capture; each team gets its scorecard"],
    ["Empty-shelf history", "Out-of-stock weeks treated as missing, not zero; corrected by in-stock rate"],
    ["Promotion effects overstated", "Control for season (+50% → +15%); experiments later"],
    ["Market shifts (new console generation)", "Forecast from similar past launches; wider ranges; human review"],
    ["Forecast bent to targets", "Forecast, plan, target separate; bias measured per team"],
    ["Over-engineering", "Ladder: complexity must beat the step below"],
], size=12, row_h=0.48, name="Risks")
box(s, X0, 6.0, 7.85, 0.85, [{"runs": [
    num(2), {"t": "Stop rule: ", "b": True, "color": T.ACCENT_1},
    {"t": "if after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, re-scope.", "color": T.BACKGROUND_1}]}],
    fill=T.TEXT_2, size=13, anchor=MSO_ANCHOR.MIDDLE, name="Stop rule")
card(s, 8.75, 1.85, 3.98, 5.0, "Trade-offs, on purpose", n=3, items=[
    {"runs": [{"t": "Explainable over the last 1% of accuracy. ", "b": True}, {"t": "Planners must defend the number; accuracy comes from better data"}], "space": 9},
    {"runs": [{"t": "Automate the routine, not the judgement. ", "b": True}, {"t": "~400 series to the model, ~50 to people"}], "space": 9},
    {"runs": [{"t": "Category first, products later. ", "b": True}, {"t": "That's today's decision level, and it's stable"}], "space": 9},
    {"runs": [{"t": "Weekly, not real-time. ", "b": True}, {"t": "No buying decision needs more"}], "space": 9},
    {"runs": [{"t": "A range, not one number. ", "b": True}, {"t": "Each category buys at its own risk level"}], "space": 9},
], size=12.5)

# 12 — First 90 days (dark close)
s = new_slide("The first 90 days", "Side by side, then a trial, then scale, with value measured, not promised", dark=True,
              notes="""
Team: 2 data scientists, 2 data engineers, a PM, and the planning lead as co-owner, a design partner rather than a stakeholder to manage. "The model proposes, the planner decides."

Value (illustrative, per EUR 100m sales, measured before promised): fewer stock-outs about EUR 75k a year; less leftover stock about EUR 110k a year; planner time 8 -> under 2 hours per cycle. Measured against categories not yet switched over, not just before vs after.

Stop rule: if after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, re-scope.

Close with three things: the current process is good and the design respects it; three traps decide success (empty shelves, late information, overstated promotions); success is measured, not claimed.
""")
phases = [("Weeks 1–2", "Discovery", "Sit in a planning cycle; check assumptions"),
          ("Weeks 3–6", "Side by side", "Model next to the spreadsheet; nothing changes yet"),
          ("Weeks 7–10", "Trial", "Headsets & Consoles × DE & FR start from the model"),
          ("Weeks 11–13", "Scale", "All categories and countries, once gates are met"),
          ("Next quarter", "Product level", "Individual products, adding up to v1")]
pw = (W - 4 * 0.25) / 5
for k, (wk, t1, t2) in enumerate(phases):
    box(s, X0 + k * (pw + 0.25), 1.95, pw, 1.75, [
        {"t": wk, "b": True, "size": 12, "color": T.ACCENT_1, "space": 2},
        {"t": t1, "b": True, "size": 16, "color": T.BACKGROUND_1, "space": 6},
        {"t": t2, "size": 12, "color": T.ACCENT_6}],
        fill=DARK_CARD, name=f"Phase {k + 1}", pad=0.15)
text(s, X0, 3.95, W, 0.9, [
    {"runs": [{"t": "Team: ", "b": True, "color": T.BACKGROUND_1},
              {"t": "2 data scientists, 2 data engineers, a PM, and the planning lead as co-owner.", "color": T.ACCENT_6}], "size": 14, "space": 6},
    {"runs": [{"t": "Golden rule: ", "b": True, "color": T.BACKGROUND_1},
              {"t": "the model proposes, the planner decides.", "color": T.ACCENT_6}], "size": 14, "space": 6},
    {"runs": [{"t": "Value, measured not promised: ", "b": True, "color": T.BACKGROUND_1},
              {"t": "per €100m sales ~€75k fewer lost sales + ~€110k less leftover stock a year; planner time 8 → under 2 hours. Compared with categories not yet switched.", "color": T.ACCENT_6}], "size": 14},
])
box(s, X0, 5.65, W, 1.05, [{"runs": [
    {"t": "Success at 90 days: ", "b": True, "color": T.ACCENT_1},
    {"t": "a forecast the planners defend in their own meeting.", "b": True, "color": T.BACKGROUND_1}], "size": 22}],
    fill=DARK_CARD, anchor=MSO_ANCHOR.MIDDLE, name="Success line", pad=0.25)

prs.core_properties.title = "Demand forecasting — HSE Data Science Case, Challenge 2"
prs.core_properties.author = "Rajinder Singh"
prs.save(OUT)
print("saved", OUT)
