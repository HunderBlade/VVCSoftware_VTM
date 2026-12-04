# -*- coding: utf-8 -*-
"""Biên dịch mã nguồn Markdown trong document/thesis/src/ thành:
  1. document/thesis/BAO_CAO_DO_AN_TOT_NGHIEP.md   (Markdown hợp nhất)
  2. document/thesis/BAO_CAO_DO_AN_TOT_NGHIEP.docx (Word chuẩn khuôn đồ án tốt nghiệp)

Chạy: python document/thesis/build_docx.py
"""
from pathlib import Path
import re
import matplotlib.image as mpimg
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
OUT_MD = HERE / "BAO_CAO_DO_AN_TOT_NGHIEP.md"
OUT_DOCX = HERE / "BAO_CAO_DO_AN_TOT_NGHIEP.docx"

SRC_FILES = [
    "00_front.md",
    "01_chuong1_tong_quan.md",
    "02_chuong2_co_so_ly_thuyet.md",
    "03_chuong3_phuong_phap_de_xuat.md",
    "04_chuong4_trien_khai_va_thuc_nghiem.md",
    "05_chuong5_ket_luan.md",
    "06_tai_lieu_tham_khao.md",
]

NAVY = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x55, 0x55, 0x55)

INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


# ------------------------------------------------------------------ XML helpers
def set_rfonts(rPr, font_name="Times New Roman"):
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(k), font_name)


def style_font(style, name="Times New Roman", size_pt=13, bold=False, italic=False, color=DARK):
    style.font.name = name
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = color
    set_rfonts(style.element.get_or_add_rPr(), name)


def add_run(p, text, font="Times New Roman", size_pt=13, bold=False, italic=False, color=DARK):
    r = p.add_run(text)
    r.font.name = font
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    set_rfonts(r._r.get_or_add_rPr(), font)
    return r


def add_inline(p, text, size_pt=13, base_bold=False, base_italic=False, base_color=DARK):
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            add_run(p, text[pos:m.start()], size_pt=size_pt, bold=base_bold, italic=base_italic, color=base_color)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            add_run(p, tok[2:-2], size_pt=size_pt, bold=True, italic=base_italic, color=base_color)
        elif tok.startswith("*") and tok.endswith("*"):
            add_run(p, tok[1:-1], size_pt=size_pt, bold=base_bold, italic=True, color=base_color)
        elif tok.startswith("`") and tok.endswith("`"):
            add_run(p, tok[1:-1], font="Consolas", size_pt=max(9.0, size_pt - 1.5),
                    bold=base_bold, italic=False, color=base_color)
        pos = m.end()
    if pos < len(text):
        add_run(p, text[pos:], size_pt=size_pt, bold=base_bold, italic=base_italic, color=base_color)


def add_field(p, instr, size_pt=11, bold=False, italic=False, color=DARK):
    def _fld(fld_type):
        r = p.add_run()
        r.font.name = "Times New Roman"
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        set_rfonts(r._r.get_or_add_rPr(), "Times New Roman")
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), fld_type)
        r._r.append(el)
        return r

    _fld("begin")
    ri = p.add_run()
    ri.font.name = "Times New Roman"
    ri.font.size = Pt(size_pt)
    set_rfonts(ri._r.get_or_add_rPr(), "Times New Roman")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    ri._r.append(it)
    _fld("separate")
    rp = add_run(p, "1", size_pt=size_pt, bold=bold, italic=italic, color=color)
    _fld("end")
    return rp


def set_update_fields(doc: Document):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def configure_a4_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(2.0)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)


def set_page_border_double(section):
    sectPr = section._sectPr
    pgBorders = OxmlElement("w:pgBorders")
    pgBorders.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "double")
        b.set(qn("w:sz"), "12")
        b.set(qn("w:space"), "24")
        b.set(qn("w:color"), "1F4E79")
        pgBorders.append(b)
    sectPr.append(pgBorders)


def set_pg_num_format(section, fmt="decimal", start=1):
    sectPr = section._sectPr
    pgNum = sectPr.find(qn("w:pgNumType"))
    if pgNum is None:
        pgNum = OxmlElement("w:pgNumType")
        sectPr.append(pgNum)
    pgNum.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNum.set(qn("w:start"), str(start))


def set_footer_page_number(section, italic=False):
    section.footer.is_linked_to_previous = False
    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.first_line_indent = Cm(0)
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    add_field(fp, "PAGE", size_pt=11, italic=italic, color=MUTED)


def set_header_text(section, text):
    section.header.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.first_line_indent = Cm(0)
    hp.paragraph_format.space_after = Pt(2)
    add_run(hp, text, size_pt=9.5, italic=True, color=MUTED)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CCCCCC"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)


# ------------------------------------------------------------------ Cover pages
def build_cover_page(doc: Document, is_subcover: bool = False):
    def _center(text, size_pt=13, bold=False, italic=False, color=DARK, before=0, after=4):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        add_run(p, text, size_pt=size_pt, bold=bold, italic=italic, color=color)
        return p

    _center("[TÊN CƠ SỞ ĐÀO TẠO / TRƯỜNG ĐẠI HỌC]", size_pt=13, bold=True)
    _center("[KHOA / BỘ MÔN]", size_pt=13, bold=True, after=36)

    if is_subcover:
        _center("BÁO CÁO ĐỒ ÁN TỐT NGHIỆP", size_pt=15, bold=True, color=NAVY, before=24, after=18)
    else:
        _center("ĐỒ ÁN TỐT NGHIỆP", size_pt=18, bold=True, color=NAVY, before=30, after=18)

    _center("ĐỀ TÀI:", size_pt=13, bold=True, before=12, after=8)
    _center(
        "TỐI ƯU HÓA ĐỘ PHỨC TẠP TÍNH TOÁN BỘ MÃ HÓA VIDEO\n"
        "VVC/H.266 (VTM 23.0) ALL-INTRA DỰA TRÊN PHÂN TÍCH BIÊN\n"
        "SOBEL THÍCH ỨNG VÀ RANDOM FOREST",
        size_pt=15, bold=True, color=NAVY, before=0, after=42,
    )

    # Info block
    tbl = doc.add_table(rows=4 if not is_subcover else 5, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_rows = [
        ("Sinh viên thực hiện:", "[HỌ VÀ TÊN SINH VIÊN]"),
        ("Mã số sinh viên:", "[MÃ SỐ SINH VIÊN]"),
        ("Chuyên ngành:", "[NGÀNH / CHUYÊN NGÀNH]"),
        ("Giảng viên hướng dẫn:", "[HỌC HÀM, HỌC VỊ, HỌ VÀ TÊN GVHD]"),
    ]
    if is_subcover:
        info_rows.append(("Giảng viên phản biện:", "[HỌC HÀM, HỌC VỊ, HỌ VÀ TÊN GVPB]"))

    # Remove borders on cover table
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    for i, (k, v) in enumerate(info_rows):
        row = tbl.rows[i]
        row.cells[0].width = Cm(6.2)
        row.cells[1].width = Cm(8.5)
        for j, txt in enumerate((k, v)):
            p = row.cells[j].paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            add_run(p, txt, size_pt=13, bold=(j == 1))

    _center("[ĐỊA ĐIỂM], tháng ... năm 20...", size_pt=13, bold=True, italic=True, before=96, after=0)


# ------------------------------------------------------------------ Block renderers
def add_heading(doc: Document, level: int, text: str, page_break=False):
    if page_break:
        doc.add_page_break()
    style_name = f"Heading {level}"
    p = doc.add_paragraph(style=style_name)
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(14)
        add_run(p, text, size_pt=15, bold=True, color=NAVY)
    elif level == 2:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        add_run(p, text, size_pt=13.5, bold=True, color=NAVY)
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        add_run(p, text, size_pt=13, bold=True, italic=True, color=DARK)
    return p


def add_body(doc: Document, text: str, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Cm(1.0) if indent else Cm(0)
    add_inline(p, text, size_pt=13)
    return p


def add_list_item(doc: Document, text: str, ordered_prefix: str = None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(1.1)
    p.paragraph_format.first_line_indent = Cm(-0.5)
    prefix = f"{ordered_prefix} " if ordered_prefix else "•  "
    add_run(p, prefix, size_pt=13, bold=bool(ordered_prefix))
    add_inline(p, text, size_pt=13)
    return p


def add_equation_block(doc: Document, eq_text: str, eq_num: str):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))
    c0, c1 = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    c0.width = Cm(13.5)
    c1.width = Cm(2.0)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.first_line_indent = Cm(0)
    p0.paragraph_format.space_before = Pt(4)
    p0.paragraph_format.space_after = Pt(4)
    add_run(p0, eq_text.strip(), size_pt=12.5, italic=True)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.first_line_indent = Cm(0)
    p1.paragraph_format.space_before = Pt(4)
    p1.paragraph_format.space_after = Pt(4)
    add_run(p1, eq_num.strip(), size_pt=12)


def add_code_block(doc: Document, lines):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    c = tbl.rows[0].cells[0]
    c.width = Cm(15.2)
    c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F6F8FA"/>'))
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:color="D0D7DE"/>'
        '<w:left w:val="single" w:sz="12" w:color="1F4E79"/>'
        '<w:bottom w:val="single" w:sz="4" w:color="D0D7DE"/>'
        '<w:right w:val="single" w:sz="4" w:color="D0D7DE"/>'
        '</w:tblBorders>'
    ))
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, "\n".join(lines), font="Consolas", size_pt=9.5, color=DARK)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, caption_raw: str, rel_path: str):
    img_path = HERE / rel_path
    if not img_path.exists():
        raise FileNotFoundError(f"Missing figure: {img_path}")
    arr = mpimg.imread(img_path)
    h_px, w_px = arr.shape[0], arr.shape[1]
    max_w_cm, max_h_cm = 15.0, 18.5
    aspect = h_px / float(w_px)
    w_cm = max_w_cm
    if w_cm * aspect > max_h_cm:
        w_cm = max_h_cm / aspect

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Cm(0)
    p_img.paragraph_format.keep_with_next = True
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.add_run().add_picture(str(img_path), width=Cm(w_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.first_line_indent = Cm(0)
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    # Use SEQ Hình so Word "Danh mục hình vẽ" (TOC \c "Hình") picks it up cleanly
    m = re.match(r"^(Hình\s+\d+(?:\.\d+)?)\s*:\s*(.+)$", caption_raw.strip())
    if m:
        add_run(p_cap, "Hình ", size_pt=11, bold=True, italic=True)
        add_field(p_cap, "SEQ Hình \\* ARABIC", size_pt=11, bold=True, italic=True)
        add_run(p_cap, f" ({m.group(1)}): {m.group(2)}", size_pt=11, italic=True)
    else:
        add_run(p_cap, caption_raw, size_pt=11, italic=True)


def add_table_caption(doc: Document, caption_raw: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    m = re.match(r"^(Bảng\s+\d+(?:\.\d+)?)\s*:\s*(.+)$", caption_raw.strip())
    if m:
        add_run(p, "Bảng ", size_pt=11.5, bold=True)
        add_field(p, "SEQ Bảng \\* ARABIC", size_pt=11.5, bold=True)
        add_run(p, f" ({m.group(1)}): {m.group(2)}", size_pt=11.5, bold=True)
    else:
        add_run(p, caption_raw, size_pt=11.5, bold=True)


def add_md_table(doc: Document, md_lines):
    def _split_row(line):
        s = line.strip().strip("|")
        cells, cur, in_code = [], [], False
        for ch in s:
            if ch == "`":
                in_code = not in_code
                cur.append(ch)
            elif ch == "|" and not in_code:
                cells.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
        cells.append("".join(cur).strip())
        return cells

    headers = _split_row(md_lines[0])
    aligns = []
    for sep in _split_row(md_lines[1]):
        if sep.startswith(":") and sep.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif sep.endswith(":"):
            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
    rows = [_split_row(l) for l in md_lines[2:]]
    ncols = len(headers)
    font_pt = 8.5 if ncols >= 7 else (9.5 if ncols >= 5 else 10.5)

    tbl = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = True
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:color="1F4E79"/>'
        '<w:bottom w:val="single" w:sz="8" w:color="1F4E79"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="D8E0E8"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))

    def _fill_row(tr, vals, is_header=False, shade=None):
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))
        for j, txt in enumerate(vals):
            cell = tr.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            if shade:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{shade}"/>'))
            p = cell.paragraphs[0]
            p.alignment = aligns[j] if j < len(aligns) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if is_header:
                add_inline(p, txt, size_pt=font_pt, base_bold=True, base_color=RGBColor(0xFF, 0xFF, 0xFF))
            else:
                add_inline(p, txt, size_pt=font_pt)

    _fill_row(tbl.rows[0], headers, is_header=True, shade="1F4E79")
    for i, rvals in enumerate(rows):
        shade = "F4F7FA" if i % 2 == 1 else None
        _fill_row(tbl.rows[i + 1], rvals, is_header=False, shade=shade)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_toc_field(doc: Document, instr: str, hint: str):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(6)
    add_field(p, instr, size_pt=12, italic=True, color=MUTED)
    p2 = doc.add_paragraph()
    p2.paragraph_format.first_line_indent = Cm(0)
    p2.paragraph_format.space_after = Pt(12)
    add_run(p2, f"({hint})", size_pt=10.5, italic=True, color=MUTED)


# ------------------------------------------------------------------ Parser
def render_markdown_to_doc(doc: Document, md_text: str, is_front: bool):
    lines = md_text.splitlines()
    i = 0
    first_heading_in_section = True
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue

        # Special TOC markers
        if s == "<!-- toc -->":
            add_toc_field(doc, 'TOC \\o "1-3" \\h \\z \\u', "Mục lục tự động — nhấn F9 trong Microsoft Word để cập nhật số trang")
            i += 1
            continue
        if s == "<!-- lof -->":
            add_toc_field(doc, 'TOC \\h \\z \\c "Hình"', "Danh mục hình vẽ tự động — nhấn F9 trong Microsoft Word để cập nhật")
            i += 1
            continue
        if s == "<!-- lot -->":
            add_toc_field(doc, 'TOC \\h \\z \\c "Bảng"', "Danh mục bảng biểu tự động — nhấn F9 trong Microsoft Word để cập nhật")
            i += 1
            continue

        # Headings
        if s.startswith("#! "):
            pb = not first_heading_in_section
            first_heading_in_section = False
            add_heading(doc, 1, s[3:].strip(), page_break=pb)
            i += 1
            continue
        if s.startswith("# "):
            pb = not first_heading_in_section
            first_heading_in_section = False
            add_heading(doc, 1, s[2:].strip(), page_break=pb)
            i += 1
            continue
        if s.startswith("## "):
            add_heading(doc, 2, s[3:].strip())
            i += 1
            continue
        if s.startswith("### "):
            add_heading(doc, 3, s[4:].strip())
            i += 1
            continue

        # Fenced blocks (equations or code)
        if s.startswith("```"):
            tag = s[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1  # consume closing ```
            if tag.startswith("eq"):
                eq_num = tag[2:].strip()
                add_equation_block(doc, "  ".join(b.strip() for b in block), eq_num)
            else:
                add_code_block(doc, block)
            continue

        # Figure: ![Caption](figures/xxx.png)
        m_img = re.match(r"^!\[([^\]]+)\]\(([^)]+)\)$", s)
        if m_img:
            add_figure(doc, m_img.group(1), m_img.group(2))
            i += 1
            continue

        # Table caption line: **Bảng X.Y: ...**
        m_tcap = re.match(r"^\*\*(Bảng\s+\d+(?:\.\d+)?\s*:[^*]+)\*\*$", s)
        if m_tcap:
            add_table_caption(doc, m_tcap.group(1))
            i += 1
            continue

        # Markdown table
        if s.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            add_md_table(doc, tbl_lines)
            continue

        # Bullet or numbered list
        if s.startswith("- "):
            add_list_item(doc, s[2:].strip())
            i += 1
            continue
        m_num = re.match(r"^(\d+\.)\s+(.+)$", s)
        if m_num:
            add_list_item(doc, m_num.group(2).strip(), ordered_prefix=m_num.group(1))
            i += 1
            continue

        # Italic/signature/plain paragraphs
        para_lines = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith("#") or nxt.startswith("```") or nxt.startswith("|")
                    or nxt.startswith("- ") or nxt.startswith("![") or nxt.startswith("<!--")
                    or re.match(r"^\d+\.\s+", nxt) or re.match(r"^\*\*(Bảng\s+\d+)", nxt)):
                break
            para_lines.append(nxt)
            i += 1
        text = " ".join(para_lines)
        if is_front and (text.startswith("*[") or text.startswith("*Sinh viên") or text.startswith("*Giảng viên") or text.startswith("**[") or text.startswith("....")):
            align = WD_ALIGN_PARAGRAPH.RIGHT if (text.startswith("*[") or text.startswith("*Sinh") or text.startswith("*Giảng") or text.startswith("**[")) else WD_ALIGN_PARAGRAPH.LEFT
            add_body(doc, text, indent=False, align=align)
        elif text.startswith("*Ghi chú:") or text.startswith("*\\*Điểm") or text.startswith("*Điểm vận hành") or text.startswith("**Từ khóa:**") or text.startswith("**Keywords:**"):
            add_body(doc, text, indent=False)
        else:
            add_body(doc, text, indent=True)


def main():
    texts = [(SRC / fn).read_text(encoding="utf-8") for fn in SRC_FILES]

    # 1. Write combined Markdown
    combined = "\n\n".join(t.replace("#! ", "# ") for t in texts)
    OUT_MD.write_text(combined, encoding="utf-8")

    # 2. Build DOCX
    doc = Document()
    style_font(doc.styles["Normal"], "Times New Roman", 13)
    for lvl, sz in ((1, 15), (2, 13.5), (3, 13)):
        style_font(doc.styles[f"Heading {lvl}"], "Times New Roman", sz, bold=True, color=NAVY if lvl < 3 else DARK)
    set_update_fields(doc)

    # Section 1: Cover + Subcover (no page numbers, double border)
    s1 = doc.sections[0]
    configure_a4_margins(s1)
    set_page_border_double(s1)
    build_cover_page(doc, is_subcover=False)
    doc.add_page_break()
    build_cover_page(doc, is_subcover=True)

    # Section 2: Front matter (Roman numerals i, ii, ...)
    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(s2)
    set_pg_num_format(s2, fmt="lowerRoman", start=1)
    set_footer_page_number(s2, italic=True)
    render_markdown_to_doc(doc, texts[0], is_front=True)

    # Section 3: Main chapters (Arabic numerals 1, 2, ...)
    s3 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(s3)
    set_pg_num_format(s3, fmt="decimal", start=1)
    set_footer_page_number(s3, italic=False)
    set_header_text(s3, "ĐỒ ÁN TỐT NGHIỆP — TỐI ƯU HÓA MÃ HÓA VVC/H.266 (VTM 23.0)")
    for idx, txt in enumerate(texts[1:]):
        if idx > 0:
            doc.add_page_break()
        render_markdown_to_doc(doc, txt, is_front=False)

    doc.save(OUT_DOCX)
    print(f"Saved: {OUT_MD} ({OUT_MD.stat().st_size:,} bytes)")
    print(f"Saved: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
