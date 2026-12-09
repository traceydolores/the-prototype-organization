#!/usr/bin/env python3
"""Render a one-page Prototype-branded PDF from a JSON spec.

Usage:
    python3 render_page.py spec.json output.pdf

Spec format:
{
  "eyebrow": "Siren Spotter",            # optional, Title Case, shown above title
  "title": "Perfectionism",              # required, keep to one line
  "subtitle": "One sentence of context", # optional
  "meta": "10 people  |  In person",     # optional small line
  "definition": "A Siren is ...",        # optional, defines any branded term
  "sections": [
    {"heading": "Heading", "type": "text", "body": "Paragraph."},
    {"heading": "Heading", "type": "steps", "items": ["Step", "Step"]},
    {"heading": "Heading", "type": "bullets", "items": ["Point", "Point"]},
    {"heading": "Heading", "type": "agenda",
     "items": [{"time": "10 min", "title": "Open", "body": "What happens."}]},
    {"heading": "Heading", "type": "scale", "low": "Strongly disagree",
     "high": "Strongly agree", "items": [{"label": "Grit", "text": "Statement."}]},
    {"heading": "Heading", "type": "lines", "prompt": "Prompt", "count": 3},  # or "fill" for 5 to 2 lines, as many as fit
    {"eyebrow": "Your Next Step", "type": "callout", "body": "One highlighted idea."},
    {"type": "handoff", "eyebrow": "Go Further", "body": "One sentence.",
     "url": "https://portal.theprototype.org/#/start", "label": "portal.theprototype.org/#/start"}
  ],
  "note": "Optional small line at the bottom, such as a research basis or disclaimer.",
  "theme": {"band": "light", "accent": "#C2508F", "accent_text": "#A63D78"}   # optional
}

Section type "timeline" is a cleaner agenda: {"heading": "...", "type": "timeline",
"items": [{"time": "5 min", "title": "Open", "body": "What happens."}]}.

Text is never shrunk to fit. If content overflows, the script exits with an
error so the wording can be shortened instead.
"""
import io
import json
import os
import sys
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Flowable, Frame, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
LOGO = os.path.join(ASSETS, "prototype-logo.png")

# Fonts: DM Sans (SIL Open Font License, see assets/fonts/OFL.txt).
REG, MED, BOLD = "Helvetica", "Helvetica", "Helvetica-Bold"
try:
    for name, f in [("DMSans", "DMSans-Regular.ttf"), ("DMSans-Medium", "DMSans-Medium.ttf"),
                    ("DMSans-Bold", "DMSans-Bold.ttf")]:
        pdfmetrics.registerFont(TTFont(name, os.path.join(ASSETS, "fonts", f)))
    REG, MED, BOLD = "DMSans", "DMSans-Medium", "DMSans-Bold"
except Exception:
    pass

NAVY = HexColor("#21406C")
TEAL = HexColor("#1D6A85")
ACCENT = HexColor("#2E8FA0")
MINT = HexColor("#84BCB1")
INK = HexColor("#1F2A3A")
MUTED = HexColor("#5E6B7A")
RULE = HexColor("#D6DCE3")
WHITE = HexColor("#FFFFFF")
DOTS = ["#84BCB1", "#2E8FA0", "#1D6A85", "#21406C", "#6E5A9E", "#A2407A", "#C97A9A"]

FOOTER_LEFT = "\u00a9 %d The Prototype Organization" % __import__("datetime").date.today().year
FOOTER_RIGHT = "Explore more skills at theprototype.org"
DISCLAIMER = "Please use this page as you see fit, guided by your best discretion and judgment."

PAGE_W, PAGE_H = letter
M = 0.7 * inch
FOOTER_H = 0.72 * inch
W = PAGE_W - 2 * M


def st(name, font, size, lead, color, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead, textColor=color, **kw)


S = {
    "b_eyebrow": st("be", BOLD, 8.5, 11, MINT, spaceAfter=6),
    "b_title": st("bt", BOLD, 26, 30, WHITE, spaceAfter=5),
    "b_sub": st("bs", REG, 11.5, 15, WHITE, spaceAfter=4),
    "b_meta": st("bm", MED, 9, 12, MINT),
    "def": st("df", REG, 9.5, 13, MUTED),
    "eyebrow": st("ey", BOLD, 8.5, 11, TEAL, spaceBefore=12, spaceAfter=2),
    "h": st("h", BOLD, 13.5, 17, NAVY, spaceBefore=11, spaceAfter=5),
    "body": st("body", REG, 10.5, 14.5, INK),
    "num": st("num", BOLD, 15, 15, ACCENT),
    "dot": st("dot", BOLD, 10.5, 14.5, ACCENT),
    "time": st("time", BOLD, 9.5, 14.5, TEAL),
    "small": st("small", REG, 8.5, 11, MUTED),
    "label": st("label", BOLD, 9.5, 13, TEAL),
    "c_eyebrow": st("ce", BOLD, 8.5, 11, MINT, spaceAfter=3),
    "c_body": st("cb", BOLD, 12, 16, WHITE),
}


def p(text, style):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), S[style])


def titled(title, body):
    t = "<font name='%s' color='#21406C'>%s</font>" % (BOLD, escape(title)) if title else ""
    b = escape(body) if body else ""
    return Paragraph(t + ("<br/>" if t and b else "") + b, S["body"])


class Rule(Flowable):
    def __init__(self, width, space=6):
        super().__init__()
        self.width, self.space = width, space

    def wrap(self, aw, ah):
        return self.width, self.space * 2

    def draw(self):
        self.canv.setStrokeColor(RULE)
        self.canv.setLineWidth(0.6)
        self.canv.line(0, self.space, self.width, self.space)


class Box(Flowable):
    def wrap(self, aw, ah):
        return 11, 11

    def draw(self):
        self.canv.setStrokeColor(MUTED)
        self.canv.setLineWidth(0.7)
        self.canv.roundRect(0, 0, 11, 11, 2, stroke=1, fill=0)


def grid(rows, widths, extra=None):
    t = Table(rows, colWidths=widths)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]
    t.setStyle(TableStyle(style + (extra or [])))
    return t


def steps(items):
    return grid([[p(str(i), "num"), p(it, "body")] for i, it in enumerate(items, 1)],
                [0.38 * inch, W - 0.38 * inch])


def bullets(items, color=None):
    dot = ParagraphStyle("dot_c", parent=S["dot"], textColor=HexColor(color)) if color else S["dot"]
    return grid([[Paragraph("•", dot), p(it, "body")] for it in items],
                [0.22 * inch, W - 0.22 * inch])


def agenda(items):
    rows = [[p(it.get("time", ""), "time"), titled(it.get("title", ""), it.get("body", ""))]
            for it in items]
    return grid(rows, [0.85 * inch, W - 0.85 * inch],
                [("TOPPADDING", (0, 0), (-1, -1), 4),
                 ("LINEBELOW", (0, 0), (-1, -2), 0.5, RULE)])


def timeline(items, accent, accent_text):
    t_style = ParagraphStyle("tl_time", parent=S["time"], textColor=HexColor(accent_text))
    rows = [[Paragraph(escape(it.get("time", "")), t_style), titled(it.get("title", ""), it.get("body", ""))]
            for it in items]
    return grid(rows, [0.85 * inch, W - 0.85 * inch],
                [("LINEBEFORE", (1, 0), (1, -1), 1.6, HexColor(accent)),
                 ("LEFTPADDING", (1, 0), (1, -1), 14),
                 ("TOPPADDING", (0, 0), (-1, -1), 3),
                 ("BOTTOMPADDING", (0, 0), (-1, -1), 9)])


def scale(sec):
    box, label = 0.32 * inch, 0.9 * inch
    head = [p("", "small"), p("1 = %s,  5 = %s" % (sec.get("low", "Strongly disagree"),
                                                    sec.get("high", "Strongly agree")), "small")]
    rows = [head + [p(str(n), "small") for n in range(1, 6)]]
    for it in sec["items"]:
        rows.append([p(it.get("label", ""), "label"), p(it["text"], "body")] + [Box() for _ in range(5)])
    return grid(rows, [label, W - label - 5 * box] + [box] * 5,
                [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                 ("ALIGN", (2, 0), (-1, -1), "CENTER"),
                 ("RIGHTPADDING", (1, 0), (1, -1), 6),
                 ("TOPPADDING", (0, 0), (-1, -1), 3),
                 ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                 ("LINEBELOW", (0, 1), (-1, -2), 0.5, RULE)])


def lines(sec):
    out = []
    if sec.get("prompt"):
        out.append(p(sec["prompt"], "body"))
    for _ in range(int(sec.get("count", 3))):
        out += [Spacer(1, 13), Rule(W, 1)]
    return out


def callout(sec):
    cell = []
    if sec.get("eyebrow"):
        cell.append(p(sec["eyebrow"], "c_eyebrow"))
    cell.append(p(sec["body"], "c_body"))
    t = Table([[cell]], colWidths=[W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 16), ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
    ]))
    return [Spacer(1, 12), t]


def handoff(sec):
    """A QR code beside one short line and a tappable link."""
    size = 0.72 * inch
    code = qr.QrCodeWidget(sec["url"])
    x1, y1, x2, y2 = code.getBounds()
    d = Drawing(size, size, transform=[size / (x2 - x1), 0, 0, size / (y2 - y1), 0, 0])
    d.add(code)
    text = []
    if sec.get("eyebrow"):
        text.append(p(sec["eyebrow"], "eyebrow"))
    label = escape(sec.get("label") or sec["url"])
    text.append(Paragraph(escape(sec["body"]) + "<br/><a href='%s' color='#1D6A85'><b>%s</b></a>" % (escape(sec["url"]), label), S["body"]))
    t = Table([[d, text]], colWidths=[size + 0.2 * inch, W - size - 0.2 * inch])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return [Spacer(1, 8), t]


def body_story(spec):
    story = []
    if spec.get("definition"):
        story += [p(spec["definition"], "def"), Spacer(1, 2), Rule(W, 5)]
    for sec in spec.get("sections", []):
        kind = sec.get("type", "text")
        if kind not in ("callout", "handoff"):
            if sec.get("eyebrow"):
                story.append(p(sec["eyebrow"], "eyebrow"))
            if sec.get("heading"):
                story.append(p(sec["heading"], "h"))
        if kind == "text":
            story.append(p(sec["body"], "body"))
        elif kind == "steps":
            story.append(steps(sec["items"]))
        elif kind == "bullets":
            story.append(bullets(sec["items"], (spec.get("theme") or {}).get("accent")))
        elif kind == "agenda":
            story.append(agenda(sec["items"]))
        elif kind == "timeline":
            th = spec.get("theme") or {}
            story.append(timeline(sec["items"], th.get("accent", "#2E8FA0"), th.get("accent_text", "#1D6A85")))
        elif kind == "scale":
            story.append(scale(sec))
        elif kind == "lines":
            story += lines(sec)
        elif kind == "callout":
            story += callout(sec)
        elif kind == "handoff":
            story += handoff(sec)
        else:
            raise SystemExit("Unknown section type: %s" % kind)
    if spec.get("note"):
        story += [Spacer(1, 14), p(spec["note"], "small")]
    return story


def band_flowables(spec):
    band = []
    th = spec.get("theme") or {}
    light = th.get("band") == "light"
    acc = HexColor(th.get("accent_text", "#A63D78"))
    def bp(text, key):
        if not light:
            return p(text, key)
        color = {"b_eyebrow": acc, "b_title": NAVY, "b_sub": MUTED, "b_meta": acc}[key]
        return Paragraph(escape(str(text)), ParagraphStyle(key + "_l", parent=S[key], textColor=color))
    if spec.get("eyebrow"):
        band.append(bp(spec["eyebrow"], "b_eyebrow"))
    band.append(bp(spec["title"], "b_title"))
    if spec.get("subtitle"):
        band.append(bp(spec["subtitle"], "b_sub"))
    if spec.get("meta"):
        band.append(bp(spec["meta"], "b_meta"))
    h = sum(x.wrap(W, 1000)[1] + x.getSpaceAfter() for x in band)
    return band, h


def draw_band(c, spec):
    band, h = band_flowables(spec)
    band_h = h + 1.3 * inch
    if band_h > 3.2 * inch:
        raise SystemExit("OVERFLOW: the title area is too long. Shorten the title or subtitle.")
    th = spec.get("theme") or {}
    light = th.get("band") == "light"
    if light:
        c.setFillColor(HexColor(th.get("accent", "#C2508F")))
        c.rect(0, PAGE_H - 0.09 * inch, PAGE_W, 0.09 * inch, stroke=0, fill=1)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.6)
        c.line(M, PAGE_H - band_h + 0.12 * inch, PAGE_W - M, PAGE_H - band_h + 0.12 * inch)
    else:
        c.setFillColor(NAVY)
        c.rect(0, PAGE_H - band_h, PAGE_W, band_h, stroke=0, fill=1)
    top = PAGE_H - 0.45 * inch
    if os.path.exists(LOGO):
        c.drawImage(LOGO, M, top - 0.26 * inch, 0.3 * inch, 0.3 * inch, mask="auto")
    c.saveState()
    t = c.beginText(M + 0.42 * inch, top - 0.16 * inch)
    t.setFont(BOLD, 9)
    t.setCharSpace(2.2)
    t.setFillColor(NAVY if light else WHITE)
    t.textOut("PROTOTYPE")
    c.drawText(t)
    c.restoreState()
    f = Frame(M, PAGE_H - band_h + 0.3 * inch, W, h + 2, 0, 0, 0, 0)
    f.addFromList(band, c)
    return band_h


def draw_footer(c):
    y = 0.42 * inch
    c.setStrokeColor(RULE)
    c.setLineWidth(0.6)
    c.line(M, y + 0.2 * inch, PAGE_W - M, y + 0.2 * inch)
    c.setFont(REG, 8)
    c.setFillColor(MUTED)
    c.drawString(M, y, FOOTER_LEFT)
    c.setFont(BOLD, 8)
    c.setFillColor(TEAL)
    c.drawRightString(PAGE_W - M, y, FOOTER_RIGHT)
    c.setFont(REG, 7)
    c.setFillColor(MUTED)
    c.drawCentredString(PAGE_W / 2, y + 0.34 * inch, DISCLAIMER)
    x0 = PAGE_W / 2 - (len(DOTS) - 1) * 5
    for i, col in enumerate(DOTS):
        c.setFillColor(HexColor(col))
        c.circle(x0 + i * 10, y + 3, 2.2, stroke=0, fill=1)


def _layout(spec, out):
    """Lay out one page. Returns the number of pieces that did not fit."""
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle(spec["title"])
    c.setAuthor("The Prototype Organization")
    band_h = draw_band(c, spec)
    draw_footer(c)
    bottom = 0.42 * inch + FOOTER_H
    top = PAGE_H - band_h - 0.25 * inch
    frame = Frame(M, bottom, W, top - bottom, 0, 0, 0, 0)
    story = body_story(spec)
    frame.addFromList(story, c)
    if not story:
        c.showPage()
        c.save()
    return len(story)


def _with_lines(spec, n):
    out = json.loads(json.dumps(spec))
    for sec in out.get("sections", []):
        if sec.get("type") == "lines" and sec.get("count") == "fill":
            sec["count"] = n
    return out


def render(spec, out):
    # "count": "fill" on a lines section writes as many lines as fit, from 5 down to 2.
    has_fill = any(sec.get("type") == "lines" and sec.get("count") == "fill"
                   for sec in spec.get("sections", []))
    for n in ([5, 4, 3, 2] if has_fill else [None]):
        trial = _with_lines(spec, n) if n else spec
        left = _layout(trial, io.BytesIO())
        if left == 0:
            _layout(trial, out)
            print("Wrote %s" % out)
            return
    raise SystemExit("OVERFLOW: content does not fit on one page (%d pieces left over). "
                     "Shorten the wording or remove a section, then render again. "
                     "Do not shrink the text." % left)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: render_page.py spec.json output.pdf")
    with open(sys.argv[1]) as fh:
        render(json.load(fh), sys.argv[2])
