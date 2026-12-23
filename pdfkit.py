"""PDF helpers for the FLIDS Resilience study material using fpdf2."""
import os
import struct

from fpdf import FPDF
from fpdf.fonts import FontFace

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def _matplotlib_font_dir():
    try:
        import matplotlib
        return os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    except Exception:
        return None


def _font_file(windows_name: str, fallback_name: str) -> str:
    """Resolve a Unicode font on common local installations."""
    candidates = []
    mpl_dir = _matplotlib_font_dir()
    if mpl_dir:
        candidates.append(os.path.join(mpl_dir, fallback_name))
    candidates.append(os.path.join("C:/Windows/Fonts", windows_name))
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    raise FileNotFoundError(f"font not found: {windows_name}/{fallback_name}")


# SEC365-compatible palette.
NAVY = (11, 18, 32)
BLUE = (6, 182, 212)
TEAL = (8, 145, 178)
CYAN2 = (34, 211, 238)
AMBER = (249, 115, 22)
RED = (239, 68, 68)
GREEN = (16, 185, 129)
PURPLE = (99, 102, 241)
GRAY = (100, 116, 139)
MGREY = (148, 163, 184)
LGRAY = (243, 246, 248)
VLGRAY = (248, 250, 252)
TXT = (15, 23, 42)
WHITE = (255, 255, 255)
LINE = (203, 213, 225)
DARK = (5, 7, 10)

_REPLACEMENTS = [
    ("→", "->"), ("←", "<-"), ("↔", "<->"), ("⇒", "=>"), ("⇐", "<="),
    ("∈", " in "), ("∉", " not in "), ("⊂", " subset-of "),
    ("⊆", " subseteq "), ("∪", " union "), ("∩", " inter "), ("∅", " emptyset "),
    ("∀", "forall "), ("∃", "exists "), ("¬", "not "),
    ("∧", " and "), ("∨", " or "), ("★", "*"), ("☆", "-"), ("✓", "[x]"),
    ("✗", "[ ]"), ("·", "-"), ("−", "-"), ("–", "-"), ("’", "'"), ("‘", "'"),
    ("“", '"'), ("”", '"'), ("„", '"'), ("…", "..."),
]


def sanitize(s: str) -> str:
    for a, b in _REPLACEMENTS:
        s = s.replace(a, b)
    return s


def png_size(path):
    with open(path, "rb") as f:
        f.seek(16)
        w, h = struct.unpack(">II", f.read(8))
    return w, h


class Doc(FPDF):
    """A4 document with SEC365 visual identity and reusable content helpers."""

    def __init__(self, short_title: str, footer_note: str):
        super().__init__(format="A4", unit="mm")
        self.set_margins(20, 24, 20)
        self.set_auto_page_break(True, margin=18)
        self.set_title(short_title)
        self.set_author("Material de apoio - grupo de pesquisa")
        self.add_font("Georgia", "", _font_file("georgia.ttf", "DejaVuSerif.ttf"))
        self.add_font("Georgia", "B", _font_file("georgiab.ttf", "DejaVuSerif-Bold.ttf"))
        self.add_font("Georgia", "I", _font_file("georgiai.ttf", "DejaVuSerif-Italic.ttf"))
        self.add_font("Segoe", "", _font_file("segoeui.ttf", "DejaVuSans.ttf"))
        self.add_font("Segoe", "B", _font_file("segoeuib.ttf", "DejaVuSans-Bold.ttf"))
        self.add_font("Segoe", "I", _font_file("segoeuii.ttf", "DejaVuSans-Oblique.ttf"))
        self.add_font("Calibri", "", _font_file("calibri.ttf", "DejaVuSans.ttf"))
        self.add_font("Calibri", "B", _font_file("calibrib.ttf", "DejaVuSans-Bold.ttf"))
        self.add_font("Consolas", "", _font_file("consola.ttf", "DejaVuSansMono.ttf"))
        self.short_title = short_title
        self.footer_note = footer_note
        self.sections = []
        self._no_chrome = False
        self._outline_has_h2 = False

    def header(self):
        if self._no_chrome or self.page_no() == 1:
            return
        self.set_y(10)
        self.set_font("Calibri", "", 7)
        self.set_text_color(*GRAY)
        self.cell(0, 3.6, sanitize(self.short_title), align="L", new_x="RIGHT", new_y="TOP")
        y = self.get_y() + 0.8
        self.set_draw_color(*LINE)
        self.set_line_width(0.3)
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.set_y(y + 3.4)

    def footer(self):
        if self._no_chrome or self.page_no() == 1:
            return
        self.set_y(-14.5)
        self.set_font("Calibri", "", 7)
        self.set_text_color(*GRAY)
        self.cell(0, 3.6, sanitize(self.footer_note), align="L")
        self.cell(0, 3.6, f"{self.page_no()}", align="R")

    def cover(self, kicker, title, subtitle, meta_lines, accent=CYAN2):
        self._no_chrome = True
        self.add_page()

        self.set_fill_color(*DARK)
        self.rect(0, 0, 210, 297, style="F")
        self.set_fill_color(7, 17, 24)
        self.rect(136, 0, 74, 297, style="F")
        self.set_draw_color(12, 36, 48)
        self.set_line_width(0.15)
        for x in range(0, 211, 12):
            self.line(x, 0, x, 297)
        for y in range(0, 298, 12):
            self.line(0, y, 210, y)

        mark_path = os.path.join(ASSETS, "flids_resilience_mark.png")
        if os.path.exists(mark_path):
            self.image(mark_path, x=150, y=28, w=42)

        # Abstract federated motif in the side panel.
        nodes = [(149, 108), (174, 96), (195, 116), (158, 143), (188, 160), (151, 184)]
        edges = [(0, 1), (1, 2), (0, 3), (3, 4), (2, 4), (3, 5)]
        self.set_draw_color(14, 82, 96)
        self.set_line_width(0.35)
        for a, b in edges:
            self.line(nodes[a][0], nodes[a][1], nodes[b][0], nodes[b][1])
        self.set_fill_color(*BLUE)
        for x, y in nodes:
            self.ellipse(x - 1.1, y - 1.1, 2.2, 2.2, style="F")
        self.set_fill_color(*AMBER)
        self.ellipse(nodes[3][0] - 1.4, nodes[3][1] - 1.4, 2.8, 2.8, style="F")

        self.set_fill_color(*BLUE)
        self.rect(0, 196, 210, 1.4, style="F")

        if os.path.exists(mark_path):
            self.image(mark_path, x=20, y=40, w=15)

        self.set_xy(20, 79)
        self.set_font("Segoe", "", 10)
        self.set_text_color(103, 232, 249)
        self.multi_cell(112, 5.5, sanitize(kicker), align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        self.set_font("Segoe", "B", 23)
        self.set_text_color(*WHITE)
        self.multi_cell(114, 10.5, sanitize(title), align="L", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.set_font("Georgia", "", 11.1)
        self.set_text_color(203, 213, 225)
        self.multi_cell(114, 6, sanitize(subtitle), align="L", new_x="LMARGIN", new_y="NEXT")

        self.set_xy(20, 207)
        self.set_font("Calibri", "", 8.5)
        self.set_text_color(148, 163, 184)
        for line in meta_lines:
            self.cell(150, 5, sanitize(line), new_x="LMARGIN", new_y="NEXT")
        self._no_chrome = False

    def toc_page(self, entries, title="Sumário"):
        self.add_page()
        self.set_font("Segoe", "B", 16)
        self.set_text_color(*NAVY)
        self.cell(0, 10, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*NAVY)
        self.set_line_width(0.8)
        y = self.get_y()
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.set_y(y + 5)
        for level, text, page in entries:
            if self.get_y() > self.page_break_trigger - 8:
                self.add_page()
                self.set_font("Segoe", "B", 10)
                self.set_text_color(*GRAY)
                self.cell(0, 5, "Sumário (cont.)", new_x="LMARGIN", new_y="NEXT")
                self.ln(2)
            if level == 1:
                self.ln(1.4)
                self.set_font("Segoe", "B", 9.8)
                self.set_text_color(*NAVY)
            elif level == 2:
                self.set_font("Georgia", "B", 9.2)
                self.set_text_color(*TEAL)
                self.set_x(self.l_margin + 5)
            else:
                self.set_font("Georgia", "", 8.8)
                self.set_text_color(*TXT)
                self.set_x(self.l_margin + 10)
            label = sanitize(text)
            if len(label) > 92:
                label = label[:89] + "..."
            self.cell(0, 5.2, label, new_x="RIGHT", new_y="TOP")
            self.set_font("Consolas", "", 8)
            self.set_text_color(*MGREY)
            self.cell(0, 5.2, str(page), align="R", new_x="LMARGIN", new_y="NEXT")

    def outline(self, title, level):
        if hasattr(self, "start_section"):
            self.start_section(sanitize(str(title)), level=level, strict=False)

    def h1(self, number, title, accent=CYAN2):
        self.add_page()
        self._outline_has_h2 = False
        self.outline(f"Capítulo {number} — {title}", 0)
        self.set_font("Segoe", "", 10)
        self.set_text_color(*accent)
        self.cell(0, 6, f"C A P I T U L O   {number}", new_x="LMARGIN", new_y="NEXT")
        self.ln(1)
        self.set_font("Georgia", "B", 19)
        self.set_text_color(*NAVY)
        self.multi_cell(0, 9, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.ln(1.5)
        self.set_draw_color(*NAVY)
        self.set_line_width(0.7)
        self.line(self.l_margin, self.get_y(), self.l_margin + 34, self.get_y())
        self.ln(5)
        self.sections.append((1, f"Cap. {number} - {title}", self.page_no()))

    def h1_plain(self, title, accent=CYAN2):
        self.add_page()
        self._outline_has_h2 = False
        self.outline(title, 0)
        self.set_font("Segoe", "", 10)
        self.set_text_color(*accent)
        self.cell(0, 6, "S E Ç Ã O", new_x="LMARGIN", new_y="NEXT")
        self.ln(1)
        self.set_font("Georgia", "B", 19)
        self.set_text_color(*NAVY)
        self.multi_cell(0, 9, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.ln(1.5)
        self.set_draw_color(*NAVY)
        self.set_line_width(0.7)
        self.line(self.l_margin, self.get_y(), self.l_margin + 34, self.get_y())
        self.ln(5)
        self.sections.append((1, title, self.page_no()))

    def h2(self, title):
        if self.get_y() > self.page_break_trigger - 24:
            self.add_page()
        self.outline(title, 1)
        self._outline_has_h2 = True
        self.ln(3.2)
        self.set_font("Segoe", "B", 12.2)
        self.set_text_color(*TEAL)
        self.multi_cell(0, 6.4, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.sections.append((2, title, self.page_no()))
        self.ln(0.4)

    def h3(self, title):
        if self.get_y() > self.page_break_trigger - 20:
            self.add_page()
        self.outline(title, 2 if self._outline_has_h2 else 1)
        self.ln(2.2)
        self.set_font("Georgia", "B", 10.6)
        self.set_text_color(*NAVY)
        self.multi_cell(0, 5.5, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.sections.append((3, title, self.page_no()))

    def _measured_lines(self, text, width, line_height, font, style, size, align="J"):
        self.set_font(font, style, size)
        lines = self.multi_cell(
            width, line_height, sanitize(text), align=align, markdown=False,
            dry_run=True, output="LINES",
        )
        return lines if isinstance(lines, list) else [str(text)]

    def p(self, text, size=10, font="Georgia", style="", color=TXT,
          align="J", before=0, after=2.5):
        if before:
            self.ln(before)
        self.set_font(font, style, size)
        self.set_text_color(*color)
        line_height = size * 0.52 + 1.35
        lines = self._measured_lines(text, 0, line_height, font, style, size, align)
        block_height = len(lines) * line_height + after
        page_usable = self.page_break_trigger - self.t_margin
        if block_height <= page_usable and self.get_y() + block_height > self.page_break_trigger:
            self.add_page()
            self.set_font(font, style, size)
            self.set_text_color(*color)
        self.multi_cell(
            0, line_height, sanitize(text), align=align,
            markdown=False, new_x="LMARGIN", new_y="NEXT",
        )
        self.ln(after)

    def lead(self, text):
        self.p(text, size=10.4, font="Georgia", style="I", color=(70, 84, 104), before=1, after=3)

    def bullets(self, items, size=9.7, marker="•"):
        self.set_font("Georgia", "", size)
        self.set_text_color(*TXT)
        line_height = size * 0.52 + 1.3
        for it in items:
            width = self.epw - 5
            lines = self._measured_lines(it, width, line_height, "Georgia", "", size)
            block_height = len(lines) * line_height + 0.7
            page_usable = self.page_break_trigger - self.t_margin
            if block_height <= page_usable and self.get_y() + block_height > self.page_break_trigger:
                self.add_page()
                self.set_font("Georgia", "", size)
                self.set_text_color(*TXT)
            x0 = self.get_x()
            self.cell(5, 5.2, marker, new_x="RIGHT", new_y="TOP")
            self.set_x(x0 + 5)
            self.multi_cell(
                width, line_height, sanitize(it), align="J",
                markdown=False, new_x="LMARGIN", new_y="NEXT",
            )
            self.ln(0.7)
        self.ln(1.0)

    def numbered(self, items, size=9.7):
        self.set_font("Georgia", "", size)
        self.set_text_color(*TXT)
        line_height = size * 0.52 + 1.3
        for i, it in enumerate(items, 1):
            width = self.epw - 7
            lines = self._measured_lines(it, width, line_height, "Georgia", "", size)
            block_height = len(lines) * line_height + 0.7
            page_usable = self.page_break_trigger - self.t_margin
            if block_height <= page_usable and self.get_y() + block_height > self.page_break_trigger:
                self.add_page()
                self.set_font("Georgia", "", size)
                self.set_text_color(*TXT)
            x0 = self.get_x()
            self.cell(7, 5.2, f"{i}.", new_x="RIGHT", new_y="TOP")
            self.set_x(x0 + 7)
            self.multi_cell(
                width, line_height, sanitize(it), align="J",
                markdown=False, new_x="LMARGIN", new_y="NEXT",
            )
            self.ln(0.7)
        self.ln(1.0)

    def table(self, headers, rows, widths=None, size=8.4, aligns=None,
              header_fill=NAVY, zebra=True):
        n = len(headers)
        if widths is None:
            widths = [self.epw / n] * n
        if aligns is None:
            aligns = ["LEFT"] * n
        self.set_font("Georgia", "", size)
        self.set_text_color(*TXT)
        self.set_draw_color(*LINE)
        with FPDF.table(
            self,
            col_widths=widths,
            text_align="LEFT",
            line_height=size * 0.58,
            headings_style=FontFace(emphasis="BOLD", color=WHITE, fill_color=header_fill),
            cell_fill_mode="ROWS",
            borders_layout="MINIMAL",
        ) as t:
            row = t.row()
            for h, a in zip(headers, aligns):
                row.cell(sanitize(h), align=a)
            for i, r in enumerate(rows):
                row = t.row()
                bg = VLGRAY if (zebra and i % 2 == 1) else WHITE
                for c_, a in zip(r, aligns):
                    row.cell(sanitize(str(c_)), align=a, style=FontFace(fill_color=bg))
        self.ln(3)

    def figure(self, filename, caption, w=168):
        path = os.path.join(ASSETS, filename)
        if not os.path.exists(path):
            self.p(f"[figura ausente: {filename}]", color=RED)
            return
        self.ln(2)
        pw, ph = png_size(path)
        w = min(w, self.epw)
        draw_h = w * ph / pw
        if self.get_y() + draw_h + 16 > self.page_break_trigger:
            self.add_page()
        x = self.l_margin + (self.epw - w) / 2
        y0 = self.get_y()
        self.image(path, x=x, y=y0, w=w)
        self.set_y(y0 + draw_h + 1.5)
        self.set_font("Georgia", "I", 8.6)
        self.set_text_color(*GRAY)
        self.multi_cell(0, 4.6, sanitize(caption), align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3.2)

    def callout(self, title, text, accent=AMBER):
        if self.get_y() > self.page_break_trigger - 30:
            self.add_page()
        self.ln(1)
        self.set_font("Segoe", "B", 9.4)
        self.set_text_color(*accent)
        self.cell(0, 5, sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*accent)
        self.set_line_width(0.8)
        y = self.get_y()
        self.line(self.l_margin, y, self.l_margin + 14, y)
        self.ln(1.1)
        self.p(text, size=9.4, before=0, after=2.8)

    def note(self, text):
        self.callout("Nota", text, accent=TEAL)

    def warn(self, text):
        self.callout("Atenção", text, accent=RED)

    def code(self, lines):
        self.ln(1)
        self.set_font("Consolas", "", 8.0)
        self.set_fill_color(*VLGRAY)
        self.set_text_color(50, 50, 60)
        for ln_ in lines:
            if self.get_y() > self.page_break_trigger - 7:
                self.add_page()
                self.set_font("Consolas", "", 8.0)
                self.set_fill_color(*VLGRAY)
                self.set_text_color(50, 50, 60)
            self.multi_cell(0, 4.25, "  " + sanitize(ln_), fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2.2)

    def hr(self):
        self.ln(2)
        self.set_draw_color(*LINE)
        self.set_line_width(0.3)
        y = self.get_y()
        self.line(self.l_margin, y, self.w - self.r_margin, y)
        self.ln(3)

    def pagebreak(self):
        self.add_page()
