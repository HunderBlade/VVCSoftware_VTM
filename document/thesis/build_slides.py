# -*- coding: utf-8 -*-
"""Sinh bộ slide thuyết trình bảo vệ đồ án tốt nghiệp (16:9, 18 slide, kèm Speaker Notes).

Đầu ra: document/thesis/SLIDE_BAO_VE_DO_AN.pptx
Chạy:   python document/thesis/build_slides.py
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

HERE = Path(__file__).resolve().parent
FIG = HERE / "figures"
OUT_PPTX = HERE / "SLIDE_BAO_VE_DO_AN.pptx"

W, H = Inches(13.333), Inches(7.5)

NAVY = RGBColor(0x1F, 0x4E, 0x79)
BLUE = RGBColor(0x2B, 0x6C, 0xB0)
ORANGE = RGBColor(0xE6, 0x51, 0x00)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
RED = RGBColor(0xC6, 0x28, 0x28)
DARK = RGBColor(0x1A, 0x20, 0x2C)
MUTED = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD_BG = RGBColor(0xF4, 0xF7, 0xFA)
CARD_BORDER = RGBColor(0xD0, 0xD7, 0xDE)
ROW_ALT = RGBColor(0xEB, 0xF1, 0xF6)
FONT = "Calibri"


def set_notes(slide, text: str):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.text = text


def add_rect(slide, x, y, w, h, fc=CARD_BG, ec=None, radius=False, lw=1.0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fc is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fc
    else:
        shp.fill.background()
    if ec is not None:
        shp.line.color.rgb = ec
        shp.line.width = Pt(lw)
    else:
        shp.line.fill.background()
    return shp


def add_textbox(slide, x, y, w, h, text="", size=15, bold=False, italic=False,
                color=DARK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=14.5, space_after=7, color=DARK):
    """items: list of str or (bold_prefix, rest_str)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            r0 = p.add_run()
            r0.text = "• " + item[0]
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
            r1 = p.add_run()
            r1.text = item[1]
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, title, body_items, accent=NAVY, size=14):
    add_rect(slide, x, y, w, h, fc=CARD_BG, ec=CARD_BORDER, radius=True, lw=1.0)
    add_rect(slide, x, y, w, 0.08, fc=accent, ec=None)
    add_textbox(slide, x + 0.12, y + 0.12, w - 0.24, 0.42, title, size=15.5, bold=True, color=accent)
    if isinstance(body_items, str):
        add_textbox(slide, x + 0.12, y + 0.52, w - 0.24, h - 0.60, body_items, size=size, color=DARK)
    else:
        add_bullets(slide, x + 0.12, y + 0.50, w - 0.24, h - 0.56, body_items, size=size, space_after=5)


def add_kpi(slide, x, y, w, h, value, label, accent=NAVY):
    add_rect(slide, x, y, w, h, fc=CARD_BG, ec=accent, radius=True, lw=1.5)
    add_textbox(slide, x + 0.08, y + 0.12, w - 0.16, 0.55, value, size=24, bold=True, color=accent,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, x + 0.08, y + 0.66, w - 0.16, h - 0.74, label, size=12.5, bold=False, color=DARK,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP)


def add_fit_image(slide, img_name, x, y, max_w, max_h, caption=None):
    path = FIG / img_name
    if not path.exists():
        raise FileNotFoundError(f"Missing figure: {path}")
    with Image.open(path) as im:
        iw, ih = im.size
    aspect = ih / float(iw)
    cap_h = 0.30 if caption else 0.0
    avail_h = max_h - cap_h
    w = max_w
    h = w * aspect
    if h > avail_h:
        h = avail_h
        w = h / aspect
    ix = x + (max_w - w) / 2.0
    iy = y + (avail_h - h) / 2.0
    slide.shapes.add_picture(str(path), Inches(ix), Inches(iy), width=Inches(w), height=Inches(h))
    if caption:
        add_textbox(slide, x, iy + h + 0.03, max_w, 0.28, caption, size=11, italic=True,
                    color=MUTED, align=PP_ALIGN.CENTER)


def add_table(slide, x, y, w, h, headers, rows, col_widths=None, font_size=12.5, highlight_row=None):
    tbl_shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(cw)

    def _cell(r, c, txt, bg, fg, bold=False, align=PP_ALIGN.CENTER):
        cell = tbl.cell(r, c)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        p = cell.text_frame.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = txt
        run.font.name = FONT
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = fg

    for j, hd in enumerate(headers):
        _cell(0, j, hd, NAVY, WHITE, bold=True, align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    for i, row in enumerate(rows):
        is_hl = (highlight_row is not None and i == highlight_row)
        bg = RGBColor(0xFD, 0xED, 0xE0) if is_hl else (ROW_ALT if i % 2 == 1 else WHITE)
        for j, val in enumerate(row):
            _cell(i + 1, j, val, bg, ORANGE if is_hl else DARK, bold=is_hl,
                  align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    return tbl_shape


def new_content_slide(prs, title: str, section_tag: str, slide_num: int, total: int = 18):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    # Top header bar
    add_rect(s, 0, 0, 13.333, 0.88, fc=NAVY)
    add_rect(s, 0, 0.88, 13.333, 0.05, fc=ORANGE)
    add_textbox(s, 0.45, 0.08, 9.8, 0.72, title, size=23, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 10.3, 0.14, 2.6, 0.58, section_tag, size=12, bold=True,
                color=RGBColor(0xFF, 0xE0, 0xB2), align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    # Footer
    add_rect(s, 0.45, 7.06, 12.43, 0.015, fc=CARD_BORDER)
    add_textbox(s, 0.45, 7.10, 10.2, 0.30,
                "Đồ án tốt nghiệp — Tối ưu hóa mã hóa VVC/H.266 (VTM 23.0) All-Intra bằng Sobel & Random Forest",
                size=10.5, italic=True, color=MUTED)
    add_textbox(s, 11.4, 7.10, 1.48, 0.30, f"{slide_num} / {total}",
                size=10.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)
    return s


# ------------------------------------------------------------------ 18 Slides
def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # 1. Cover
    s1 = prs.slides.add_slide(blank)
    add_rect(s1, 0, 0, 13.333, 7.5, fc=NAVY)
    add_rect(s1, 0, 0, 0.35, 7.5, fc=ORANGE)
    add_textbox(s1, 0.85, 0.55, 11.8, 0.65,
                "[TÊN TRƯỜNG ĐẠI HỌC]  |  [KHOA / BỘ MÔN]",
                size=15, bold=True, color=RGBColor(0xD0, 0xE1, 0xF9))
    add_textbox(s1, 0.85, 1.35, 11.8, 0.45,
                "BÁO CÁO BẢO VỆ ĐỒ ÁN TỐT NGHIỆP",
                size=16, bold=True, color=RGBColor(0xFF, 0xCC, 0x80))
    add_textbox(s1, 0.85, 1.90, 11.8, 1.85,
                "TỐI ƯU HÓA ĐỘ PHỨC TẠP TÍNH TOÁN BỘ MÃ HÓA VIDEO\n"
                "VVC/H.266 (VTM 23.0) ALL-INTRA DỰA TRÊN PHÂN TÍCH BIÊN\n"
                "SOBEL THÍCH ỨNG VÀ RANDOM FOREST",
                size=27, bold=True, color=WHITE)
    add_rect(s1, 0.85, 4.15, 11.6, 2.25, fc=RGBColor(0x16, 0x3A, 0x5C), ec=RGBColor(0x4A, 0x7C, 0xAA), radius=True)
    add_textbox(s1, 1.15, 4.35, 5.4, 1.85,
                "Sinh viên thực hiện: [HỌ VÀ TÊN SINH VIÊN]\n"
                "Mã số sinh viên: [MÃ SỐ SINH VIÊN]\n"
                "Chuyên ngành: [NGÀNH / CHUYÊN NGÀNH]",
                size=15, color=WHITE)
    add_textbox(s1, 6.85, 4.35, 5.4, 1.85,
                "Giảng viên hướng dẫn: [HỌ VÀ TÊN GVHD]\n"
                "Nền tảng: VVC Test Model (VTM 23.0)\n"
                "[ĐỊA ĐIỂM], tháng ... năm 20...",
                size=15, color=WHITE)
    set_notes(s1, "Kính chào quý thầy cô trong hội đồng. Hôm nay em xin trình bày đồ án tốt nghiệp với đề tài: Tối ưu hóa độ phức tạp tính toán bộ mã hóa video VVC/H.266 (VTM 23.0) All-Intra dựa trên phân tích biên Sobel thích ứng và Random Forest.")

    # 2. Agenda
    s2 = new_content_slide(prs, "Nội dung trình bày", "Tổng quan", 2)
    agenda = [
        ("1", "Đặt vấn đề & Mục tiêu", "Bối cảnh VVC/H.266, 2 nút thắt All-Intra (QTMT & 67 chế độ) và khoảng trống nghiên cứu.", NAVY),
        ("2", "Cơ sở lý thuyết", "Kiến trúc lai VVC, phân hoạch QTMT, Dual-Tree, RDO, BD-Rate (PCHIP), Sobel & Random Forest.", BLUE),
        ("3", "Phương pháp đề xuất", "Framework lai trên VTM 23.0: Sobel 10-bit bảo toàn MPM + Random Forest 12 cây (τ = 0,60).", GREEN),
        ("4", "Triển khai & Thực nghiệm", "Bit-exact parity 16/16, Benchmark 34 chuỗi, 18 CTC & 4K, Ablation, B1 (16f) và B3 Profiling.", ORANGE),
        ("5", "Kết luận & Hướng phát triển", "Tổng kết kết quả, các hạn chế khách quan và 4 hướng mở rộng tiếp theo.", RED),
    ]
    for idx, (num, hd, desc, col) in enumerate(agenda):
        y = 1.25 + idx * 1.10
        add_rect(s2, 0.65, y, 0.85, 0.90, fc=col, radius=True)
        add_textbox(s2, 0.65, y, 0.85, 0.90, num, size=24, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rect(s2, 1.65, y, 11.0, 0.90, fc=CARD_BG, ec=CARD_BORDER, radius=True)
        add_textbox(s2, 1.85, y + 0.06, 10.6, 0.36, hd, size=17, bold=True, color=col)
        add_textbox(s2, 1.85, y + 0.42, 10.6, 0.44, desc, size=14, color=DARK)
    set_notes(s2, "Bài trình bày gồm 5 phần chính: Đặt vấn đề và mục tiêu; Cơ sở lý thuyết; Phương pháp đề xuất; Triển khai hệ thống và kết quả thực nghiệm; cuối cùng là Kết luận và hướng phát triển.")

    # 3. Problem statement
    s3 = new_content_slide(prs, "Đặt vấn đề & Hai nút thắt tính toán VVC All-Intra", "Chương 1", 3)
    add_kpi(s3, 0.55, 1.15, 2.85, 1.20, "30%–50%", "Tiết kiệm bitrate so với HEVC", GREEN)
    add_kpi(s3, 3.60, 1.15, 2.85, 1.20, "8× – 10×", "Độ phức tạp encoder tăng thêm", RED)
    add_card(s3, 0.55, 2.55, 5.90, 2.05, "Nút thắt 1: Phân hoạch khối QTMT", [
        ("CTU 128×128: ", "mở rộng từ QT sang QT + BT + TT (6 nhánh chia)."),
        ("Đệ quy RDO: ", "tối đa 3 tầng MTT lồng nhau xuống tới 4×4."),
        "Chiếm phần lớn thời gian CPU trong mã hóa All-Intra.",
    ], accent=NAVY)
    add_card(s3, 0.55, 4.78, 5.90, 2.05, "Nút thắt 2: Dự đoán Intra 67 chế độ", [
        ("Không gian góc: ", "tăng từ 35 (HEVC) lên 67 chế độ + MRL, ISP, MIP."),
        ("Tìm kiếm 2 vòng: ", "Hadamard SATD trên các mode chẵn, tinh chỉnh lẻ, rồi Full RDO."),
    ], accent=ORANGE)
    add_fit_image(s3, "f2_2_qtmt_splits.png", 6.65, 1.30, 6.20, 4.90,
                  "Sáu kiểu chia QTMT (NO_SPLIT, QT, BT_H, BT_V, TT_H, TT_V) và ví dụ CTU 128×128")
    add_textbox(s3, 6.65, 6.25, 6.20, 0.55,
                "Cần thuật toán giảm độ phức tạp gọn nhẹ nhưng bảo toàn BD-Rate < 1% và tương thích chuẩn VVC.",
                size=13.5, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    set_notes(s3, "VVC/H.266 giúp giảm 30 đến 50% bitrate so với HEVC nhưng độ phức tạp bộ mã hóa tăng 8 đến 10 lần. Ở chế độ All-Intra, hai nút thắt lớn nhất là cây phân hoạch 6 nhánh QTMT và tìm kiếm RDO trên 67 chế độ dự đoán intra.")

    # 4. Objectives & Gaps
    s4 = new_content_slide(prs, "Mục tiêu, Phạm vi & Khoảng trống nghiên cứu", "Chương 1", 4)
    add_card(s4, 0.55, 1.18, 6.0, 5.65, "Mục tiêu & Phạm vi đồ án", [
        ("Mục tiêu nén: ", "Giảm thời gian mã hóa All-Intra đáng kể nhưng giữ BD-Rate trung bình < 1,0%."),
        ("Kết hợp 2 tầng: ", "Sobel 3×3 rút gọn hướng Intra + Random Forest dừng sớm QTMT."),
        ("Kiến trúc sạch: ", "Tích hợp trực tiếp C++ trong VTM 23.0, không thư viện ngoài, không sửa CommonLib / DecoderLib."),
        ("Phạm vi nghiên cứu: ", "All-Intra (cfg/encoder_intra_vtm.cfg, 10-bit, DualITree=1), 4 mức QP ∈ {22, 27, 32, 37}, can thiệp khối Luma 16×16 đến 32×32."),
    ], accent=NAVY, size=14.5)
    add_card(s4, 6.78, 1.18, 6.0, 5.65, "Khoảng trống từ các nghiên cứu trước", [
        ("Sai lệch 8-bit vs 10-bit: ", "Ngưỡng gradient 8-bit áp dụng lên VTM 10-bit (0..1023) gây cắt nhầm chi tiết."),
        ("Lệch góc atan2: ", "Bảng góc VVC chia phi tuyến (kAngTable), dùng atan2 tuyến tính sai 3–4 mode."),
        ("Bỏ sót MPM: ", "Cắt tỉa quá mạnh làm mất Most Probable Modes có chi phí CABAC thấp."),
        ("Data leakage & phụ thuộc: ", "Chia mẫu CU ngẫu nhiên gây rò rỉ dữ liệu; mô hình CNN nặng hoặc phụ thuộc runtime ngoài."),
        ("VTM 23.0 khó hơn: ", "Đã bật sẵn 7 fast tools mặc định (LCTUFast, PBIntraFast, ISPFast, FastMIP, FastLFNST, AMaxBT, TransformSkipFast)."),
    ], accent=ORANGE, size=14)
    set_notes(s4, "Đồ án đặt mục tiêu giảm thời gian mã hóa VTM 23.0 với BD-Rate dưới 1%, đồng thời khắc phục các hạn chế thường gặp ở nghiên cứu trước như sai thang 10-bit, lệch bảng góc phi tuyến, mất MPM hay rò rỉ dữ liệu train/test.")

    # 5. Theory
    s5 = new_content_slide(prs, "Cơ sở lý thuyết: Bộ mã hóa lai VVC & Dự đoán Intra", "Chương 2", 5)
    add_fit_image(s5, "f2_1_hybrid_encoder.png", 0.45, 1.15, 7.15, 4.30,
                  "Sơ đồ khối bộ mã hóa lai VVC/H.266 (All-Intra bỏ qua nhánh Inter)")
    add_fit_image(s5, "f2_3_intra_modes.png", 7.75, 1.10, 5.15, 4.45,
                  "67 chế độ dự đoán intra (0: Planar, 1: DC, 2–66: góc)")
    add_rect(s5, 0.55, 5.62, 12.23, 1.25, fc=CARD_BG, ec=CARD_BORDER, radius=True)
    add_bullets(s5, 0.72, 5.68, 11.9, 1.15, [
        ("Tối ưu RDO & chỉ số JVET: ", "Cực tiểu hóa J = D + λ·R; đánh giá đánh đổi bằng BD-Rate / BD-PSNR nội suy đơn điệu PCHIP qua 4 mức QP."),
        ("Dual-Tree Intra (DualITree=1): ", "Cây phân hoạch Luma và Chroma tách rời từ cấp 64×64; mọi thuật toán Luma phải giữ an toàn cho Chroma."),
    ], size=13.5, space_after=4)
    set_notes(s5, "Hình trái minh họa luồng mã hóa lai VVC dựa trên khối, trong đó phần tốn kém nhất ở All-Intra là chọn phân hoạch QTMT và tìm kiếm 67 chế độ intra trên hình phải. Đánh giá nén dùng công thức BD-Rate nội suy PCHIP chuẩn JVET.")

    # 6. Architecture
    s6 = new_content_slide(prs, "Kiến trúc tổng thể Framework lai trên VTM 23.0", "Chương 3", 6)
    add_fit_image(s6, "fig1_architecture.png", 0.45, 1.15, 7.65, 5.65,
                  "Kiến trúc hai tầng tích hợp trực tiếp trong EncoderLib của VTM 23.0")
    add_card(s6, 8.28, 1.18, 4.55, 2.75, "Điều khiển CLI hợp nhất", [
        ("--FastSobelIntra=1|0 ", "(mặc định 1)"),
        ("--FastAIQTMT=1|0 ", "(mặc định 1)"),
        ("--FastAIQTMTThresh ", "(mặc định 0,60)"),
        "1 bản build chạy 4 chế độ: Anchor (0/0), Sobel (1/0), AI (0/1), Hybrid (1/1).",
    ], accent=NAVY, size=13.5)
    add_card(s6, 8.28, 4.10, 4.55, 2.72, "Nguyên tắc tích hợp sạch", [
        ("Chỉ sửa phía Encoder: ", "7 tệp C++ sửa + 1 header mới."),
        ("Zero-dependency: ", "Không cần thư viện AI ngoài khi chạy."),
        ("Tương thích chuẩn: ", "0 sửa đổi trong CommonLib, DecoderLib và cfg/."),
    ], accent=GREEN, size=13.5)
    set_notes(s6, "Framework gồm hai tầng bổ trợ nhau: Tầng 1 rút gọn tập ứng viên RMD bằng Sobel trong IntraSearch.cpp; Tầng 2 dừng sớm nhánh chia QTMT bằng Random Forest trong EncCu.cpp. Cả hai được bật tắt linh hoạt qua 3 cờ dòng lệnh trên một file thực thi duy nhất.")

    # 7. Sobel Fast Intra
    s7 = new_content_slide(prs, "Phương pháp 1: Sobel Fast Intra thích ứng 10-bit", "Chương 3", 7)
    add_card(s7, 0.50, 1.12, 6.75, 5.75, "Năm cơ chế cốt lõi trong IntraSearch.cpp", [
        ("1. Chuẩn hóa 10-bit: ", "mag8 = (|Gx| + |Gy|) × 0,25 × 2^(8−B); đưa dải 10-bit [0..1023] về thang 8-bit chuẩn."),
        ("2. Bộ đệm POC an toàn luồng: ", "Tính G_frame_avg 1 lần/khung hình qua biến thành viên m_sobelCachedPoc."),
        ("3. Ngưỡng động theo QP & nội dung: ", "θ_pixel, θ_flat tự co giãn theo s_QP và s_content; khối phẳng chỉ giữ 5 mode {0, 1, 18, 50, 34}."),
        ("4. Ánh xạ chính xác kAngTable[17]: ", "Đối chiếu trực tiếp độ dốc (-Gy, Gx) với bảng góc VVC; R ≥ 0,28 giữ ±1 (3 góc), R < 0,28 giữ ±2 (5 góc)."),
        ("5. Bảo toàn MPM & bỏ SATD lẻ: ", "Luôn hợp nhất ≤ 6 MPM trên Reference Line 0, bù fallback và bỏ qua vòng tinh chỉnh mode lẻ lần 2."),
    ], accent=GREEN, size=13.8)
    add_fit_image(s7, "f3_2_sobel_flow.png", 7.40, 1.05, 5.45, 5.85,
                  "Lưu đồ thuật toán rút gọn chế độ Intra bằng Sobel")
    set_notes(s7, "Module Sobel chuẩn hóa độ lớn gradient về thang 8-bit, dùng ngưỡng động theo QP và độ phức tạp từng khung hình. Điểm then chốt giữ chất lượng là ánh xạ đúng bảng góc kAngTable của VVC và luôn bảo toàn đầy đủ 6 chế độ MPM.")

    # 8. Dataset pipeline
    s8 = new_content_slide(prs, "Phương pháp 2: Pipeline dữ liệu sạch không rò rỉ (Track A)", "Chương 3", 8)
    add_fit_image(s8, "f3_3_data_pipeline.png", 0.45, 1.12, 12.43, 2.35,
                  "Quy trình tự động từ trích xuất dữ liệu Anchor đến huấn luyện và sinh mã C++")
    add_kpi(s8, 0.55, 3.65, 2.90, 1.15, "21 chuỗi", "Nguồn extra_y4m độc lập\n(0 trùng CTC & 4K)", NAVY)
    add_kpi(s8, 3.65, 3.65, 2.90, 1.15, "80.000 mẫu", "Cân bằng 20.000 / QP\n(từ 180.649 bản ghi thô)", BLUE)
    add_kpi(s8, 6.75, 3.65, 2.90, 1.15, "14 / 3 / 4", "GroupShuffleSplit theo chuỗi\n(Train / Val / Test)", GREEN)
    add_kpi(s8, 9.85, 3.65, 2.93, 1.15, "16 đặc trưng", "Tính trong 1 lượt quét pixel\n(Hình học, Độ sáng, Biên, 4 góc)", ORANGE)
    add_rect(s8, 0.55, 5.02, 12.23, 1.80, fc=CARD_BG, ec=CARD_BORDER, radius=True)
    add_bullets(s8, 0.72, 5.10, 11.9, 1.65, [
        ("Làm sạch nghiêm ngặt: ", "Loại 2.188 dòng ngoài miền sub-CTU (giữ đúng 16×16, 16×32, 32×16, 32×32) và 4 mức QP ∈ {22, 27, 32, 37}; 0 mẫu lỗi pixel âm."),
        ("Chống data leakage tuyệt đối: ", "14 chuỗi Train (54.824 mẫu), 3 chuỗi Validation (10.160 mẫu) chọn ngưỡng τ, 4 chuỗi Held-out Test (15.016 mẫu)."),
        ("16 đặc trưng nhẹ: ", "width, height, qp, log2_w, log2_h, aspect_ratio, mean_val, var_val, std_val, mean_gx, mean_gy, grad_ratio, total_grad, diff_horz, diff_vert, quad_var."),
    ], size=13.5, space_after=4)
    set_notes(s8, "Để tránh rò rỉ dữ liệu, dữ liệu huấn luyện được trích xuất hoàn toàn từ 21 chuỗi extra_y4m riêng biệt, làm sạch thành 80.000 mẫu cân bằng 4 mức QP và chia tập theo tên chuỗi video bằng GroupShuffleSplit.")

    # 9. RF & threshold
    s9 = new_content_slide(prs, "Mô hình Random Forest 12 cây & Ngưỡng bất đối xứng τ = 0,60", "Chương 3", 9)
    add_fit_image(s9, "fig2_rf_analysis.png", 0.45, 1.12, 8.20, 5.70,
                  "(a) Top-8 đặc trưng quan trọng nhất; (b) Quét ngưỡng τ trên tập Validation (N = 10.160)")
    add_kpi(s9, 8.80, 1.18, 1.95, 1.15, "79,22%", "Test Acc (@0,50)\nAUC = 0,8524", NAVY)
    add_kpi(s9, 10.88, 1.18, 1.95, 1.15, "97,42%", "Val SPLIT Recall\n(@τ = 0,60)", GREEN)
    add_kpi(s9, 8.80, 2.48, 1.95, 1.15, "82,70%", "Val NO_SPLIT Prec.\n(cắt 11,66% nhánh)", BLUE)
    add_kpi(s9, 10.88, 2.48, 1.95, 1.15, "83,36%", "Test NO_SPLIT Prec.\n(Acc 79,31% @0,60)", ORANGE)
    add_card(s9, 8.80, 3.80, 4.03, 3.00, "Ý nghĩa thiết kế", [
        ("Đặc trưng chủ đạo: ", "std_val (28,4%), var_val (26,5%), total_grad (17,2%), quad_var (6,8%), qp (5,9%)."),
        ("Ngưỡng bất đối xứng τ = 0,60: ", "Ưu tiên giữ phép chia thật (SPLIT Recall ~97,4%) để kiểm soát BD-Rate < 1%."),
    ], accent=NAVY, size=13.5)
    set_notes(s9, "Mô hình Random Forest gồm 12 cây độ sâu 6 đạt AUC-ROC 0,8524. Khi nâng ngưỡng xác suất NO_SPLIT từ 0,50 lên 0,60 trên tập validation, tỉ lệ giữ lại các phép chia thật đạt 97,42% và độ chính xác dừng sớm đạt 82,70%.")

    # 10. C++ integration
    s10 = new_content_slide(prs, "Tích hợp C++ Zero-Dependency & Cơ chế an toàn", "Chương 3 & 4", 10)
    add_fit_image(s10, "f3_4_enccu_flow.png", 0.45, 1.08, 6.20, 5.80,
                  "Lưu đồ tích hợp dừng sớm Random Forest trong EncCu::xCompressCU")
    add_card(s10, 6.82, 1.15, 6.00, 2.75, "Xuất mã header-only CuSplitPredictor.h", [
        ("Kích thước 107,3 KB (5.532 dòng): ", "Biên dịch 12 cây thành các lệnh if-else thuần C++."),
        ("Khớp mô hình Python 100%: ", "Kiểm chứng 500 mẫu cho sai lệch tối đa 0,000002 và đồng thuận 100,00% tại τ = 0,60."),
        ("Phẳng tuyệt đối: ", "var_val == 0 dừng chia ngay tức thì."),
    ], accent=BLUE, size=14)
    add_card(s10, 6.82, 4.08, 6.00, 2.75, "Ba chốt bảo vệ trong EncCu::xCompressCU", [
        ("Bảo vệ Dual-Tree & biên ảnh: ", "Chỉ xét Luma 16 ≤ W, H ≤ 32 nằm trọn trong ảnh, giữ nguyên Chroma và khối biên."),
        ("Single-pass cache (aiSplitEvaluated): ", "Chỉ tính 16 đặc trưng và suy luận 1 lần/CU, dùng chung cho cả 5 nhánh chia QT/BT/TT."),
        ("Sửa lỗi nền: ", "Sửa công thức Gy của Sobel, kẹp var_val ≥ 0, sửa kiểm tra thư mục Windows."),
    ], accent=GREEN, size=14)
    set_notes(s10, "Toàn bộ 12 cây được sinh tự động thành tệp header C++ thuần không phụ thuộc thư viện ngoài, khớp 100% với mô hình Python. Trong EncCu.cpp, biến cờ aiSplitEvaluated đảm bảo chỉ suy luận đúng 1 lần cho mỗi khối CU.")

    # 11. Environment & Parity
    s11 = new_content_slide(prs, "Môi trường thực nghiệm & Kiểm chứng tính đúng đắn", "Chương 4", 11)
    add_table(s11, 0.50, 1.15, 12.33, 2.45,
              ["Môi trường", "Phần cứng & Hệ điều hành", "Trình biên dịch & Thực thi", "Vai trò trong đồ án"],
              [
                  ["Cục bộ (Windows)", "Windows 11 Pro, x64", "VS 2026 MSVC 19.51, Release AVX2", "Biên dịch nhanh, test 64×64, kiểm tra DecoderApp"],
                  ["Cụm HPC Slurm\n(h200node01)", "2× Intel Xeon Platinum 8480C\nUbuntu 24.04 (32 GB cgroup)", "GCC 13.3.0, Release AVX2\nEncoderAppStatic (--workers 1)", "Toàn bộ benchmark chính thức, B1, B2, B3, Phase 0"],
              ],
              col_widths=[2.3, 3.3, 3.4, 3.33], font_size=12.5)
    add_card(s11, 0.50, 3.85, 6.00, 2.95, "Bit-exact Anchor Parity (Phase 0 — Job 227784)", [
        ("Đối chiếu từng byte (cmp -s & SHA-256): ", "So sánh VTM 23.0 gốc vs bản tích hợp đặt --FastSobelIntra=0 --FastAIQTMT=0."),
        ("Kết quả 16 / 16 khớp tuyệt đối: ", "4 chuỗi (BQSquare, BQMall, FourPeople, Cactus) × 4 QP (6.454 – 254.334 bytes)."),
        ("Kết luận: ", "Không có bất kỳ tác dụng phụ nào khi tắt hai cờ."),
    ], accent=GREEN, size=14)
    add_card(s11, 6.83, 3.85, 6.00, 2.95, "Tương thích giải mã & Quy chuẩn đo --workers 1", [
        ("Giải mã DecoderApp chuẩn: ", "Hoàn thành trong 0,110 giây với 0 lỗi bitstream."),
        ("Tại sao bắt buộc --workers 1: ", "Chạy --workers 4 trước đây bị tranh chấp hyper-threading/L3, thổi phồng lên +12,36%. Đo đơn tiến trình theo [user] CPU time bảo đảm trung thực."),
    ], accent=NAVY, size=14)
    set_notes(s11, "Toàn bộ benchmark chính thức được chạy đơn tiến trình trên cụm HPC Slurm để loại bỏ nhiễu tranh chấp cache. Kiểm chứng Phase 0 xác nhận 16/16 trường hợp trùng khớp từng byte với VTM 23.0 gốc khi tắt cờ, và DecoderApp giải mã 0 lỗi.")

    # 12. 34 sequences
    s12 = new_content_slide(prs, "Kết quả Benchmark trên 34 chuỗi chuẩn (--workers 1)", "Chương 4", 12)
    add_fit_image(s12, "fig3_benchmark_34seq.png", 0.45, 1.12, 7.65, 5.70,
                  "Phân bố Time Saving theo lớp độ phân giải / QP và RD Trade-off trên 34 chuỗi")
    add_kpi(s12, 8.28, 1.15, 2.15, 1.15, "+5,96%", "Tiết kiệm TB\n(9,98s → 9,42s)", NAVY)
    add_kpi(s12, 10.62, 1.15, 2.15, 1.15, "+0,70%", "BD-Rate TB\n(-0,052 dB)", GREEN)
    add_kpi(s12, 8.28, 2.45, 2.15, 1.15, "34 / 34", "100% chuỗi dương\n(đỉnh +11,51%)", BLUE)
    add_kpi(s12, 10.62, 2.45, 2.15, 1.15, "1,06×", "Hệ số tăng tốc\n(4 mức QP)", ORANGE)
    add_table(s12, 8.28, 3.78, 4.50, 3.00,
              ["Nhóm / QP", "Số chuỗi", "ΔT (%)", "BD-Rate"],
              [
                  ["Class D (416×240)", "14", "+6,92%", "+0,90%"],
                  ["Class CIF (352×288)", "9", "+5,64%", "+0,65%"],
                  ["Class QCIF (176×144)", "11", "+5,02%", "+0,48%"],
                  ["QP 22 / 27 / 32 / 37", "34", "+4,7 / +6,2 / +6,5 / +5,8%", "+0,70% TB"],
              ],
              col_widths=[1.85, 0.70, 1.15, 0.80], font_size=11)
    set_notes(s12, "Trên 34 chuỗi chuẩn, framework đạt mức tiết kiệm trung bình 5,96% với BD-Rate chỉ +0,70%, toàn bộ 34/34 chuỗi đều tiết kiệm dương. Đỉnh tốc độ rơi vào nhóm QP 27-32 và Class D nơi mật độ khối 16/32 nhiều hơn QCIF.")

    # 13. 18 CTC + 4K
    s13 = new_content_slide(prs, "Đánh giá tổng quát hóa: 18 chuỗi Modified CTC & UHD 4K", "Chương 4", 13)
    add_fit_image(s13, "f4_2_ctc_class.png", 0.45, 1.15, 7.60, 4.35,
                  "Hiệu năng theo từng lớp độ phân giải trên tập unseen Modified CTC và UHD 4K")
    add_kpi(s13, 8.25, 1.18, 2.20, 1.25, "+8,81%", "ΔT trên 18 CTC\n(1,10×, đỉnh +14,98%)", NAVY)
    add_kpi(s13, 10.63, 1.18, 2.20, 1.25, "+0,73%", "BD-Rate 18 CTC\n(-0,042 dB)", GREEN)
    add_kpi(s13, 8.25, 2.60, 2.20, 1.25, "+6,73%", "ΔT trên 2 UHD 4K\n(1,07×, 3840×2160)", BLUE)
    add_kpi(s13, 10.63, 2.60, 2.20, 1.25, "+0,11%", "BD-Rate UHD 4K\n(-0,004 dB)", ORANGE)
    add_card(s13, 8.25, 4.02, 4.58, 2.80, "Nhận xét nổi bật (100% Unseen)", [
        ("Hiệu quả cao ở HD: ", "Class B 1080p đạt +10,43% (BD-Rate +0,53%); Class E 720p đạt +10,21%."),
        ("UHD 4K rất ổn định: ", "crowd_run đạt +8,36% (+0,14% BD-Rate); ducks_take_off +5,11% (+0,08%)."),
        ("Ổn định theo QP: ", "+7,60% (QP22) đến +9,82% (QP27)."),
    ], accent=NAVY, size=13)
    add_textbox(s13, 0.50, 5.65, 7.55, 1.15,
                "Ghi chú: Toàn bộ 18 chuỗi Modified CTC (115,51s → 104,72s) và 2 chuỗi UHD 4K Xiph hoàn toàn không xuất hiện trong tập huấn luyện extra_y4m.",
                size=13, italic=True, color=MUTED)
    set_notes(s13, "Trên 18 chuỗi Modified CTC chưa từng thấy trong lúc huấn luyện, hiệu quả tăng lên +8,81% với BD-Rate +0,73%, đặc biệt nhóm Full HD đạt +10,43%. Trên 2 chuỗi UHD 4K, hệ thống giảm 6,73% thời gian với BD-Rate chỉ +0,11%.")

    # 14. Ablation & Threshold sweep
    s14 = new_content_slide(prs, "Thực nghiệm bóc tách (Ablation) & Quét ngưỡng τ", "Chương 4", 14)
    add_fit_image(s14, "f4_3_ablation.png", 0.45, 1.12, 6.25, 3.25,
                  "Đóng góp riêng lẻ và kết hợp trên 6 chuỗi JVET CTC đại diện")
    add_fit_image(s14, "f4_4_threshold_tradeoff.png", 6.80, 1.12, 6.05, 3.25,
                  "Đường cong đánh đổi tốc độ – BD-Rate theo ngưỡng τ")
    add_table(s14, 0.50, 4.55, 6.15, 2.25,
              ["Cấu hình (6 chuỗi)", "ΔT (%)", "Speedup", "BD-Rate", "BD-PSNR"],
              [
                  ["Chỉ Sobel", "+4,07%", "1,04×", "+0,64%", "-0,040 dB"],
                  ["Chỉ AI (τ = 0,60)", "+4,15%", "1,04×", "+0,18%", "-0,009 dB"],
                  ["Hybrid (τ = 0,60)", "+8,41%", "1,09×", "+0,96%", "-0,058 dB"],
              ],
              col_widths=[2.15, 1.0, 0.95, 1.0, 1.05], font_size=11.5, highlight_row=2)
    add_table(s14, 6.85, 4.55, 5.95, 2.25,
              ["Ngưỡng τ", "ΔT (%)", "Speedup", "BD-Rate", "BD-PSNR"],
              [
                  ["0,70", "+5,69%", "1,06×", "+0,83%", "-0,051 dB"],
                  ["0,65", "+6,38%", "1,07×", "+0,75%", "-0,047 dB"],
                  ["0,60 (Chọn)", "+8,41%", "1,09×", "+0,96%", "-0,058 dB"],
                  ["0,55 / 0,50", "+9,65 / +13,16%", "1,11 / 1,15×", "+1,11 / +1,39%", "-0,066 / -0,080"],
              ],
              col_widths=[1.35, 1.35, 1.05, 1.15, 1.05], font_size=11.5, highlight_row=2)
    set_notes(s14, "Thực nghiệm bóc tách cho thấy Sobel đóng góp +4,07% và AI đóng góp +4,15%, khi kết hợp đạt +8,41% (gần cộng tính). Quét ngưỡng runtime chứng minh τ = 0,60 là điểm cân bằng tốt nhất giữ BD-Rate dưới 1% (+0,96%).")

    # 15. B1 & B3
    s15 = new_content_slide(prs, "Kiểm chứng đa frame (B1) & Profiling Overhead (B3)", "Chương 4", 15)
    add_fit_image(s15, "f4_5_b1_multiframe.png", 0.45, 1.12, 6.45, 4.05,
                  "B1: 16 frame, ghim 1 lõi CPU, lặp 5 lần xen kẽ (6 chuỗi CTC)")
    add_fit_image(s15, "f4_6_b3_overhead.png", 7.05, 1.12, 5.83, 4.05,
                  "B3: Tỉ lệ overhead thực thi của hai hook trên tổng thời gian user")
    add_card(s15, 0.50, 5.28, 6.35, 1.62, "Kết luận kiểm chứng đa frame B1 (120/120 tasks)", [
        ("Trung bình 5 lần lặp: ", "+9,69% ± 0,48% (1,11×), BD-Rate +0,98% (-0,060 dB)."),
        "Độ lệch chuẩn rất nhỏ (±0,23%–1,22%), xác nhận xu hướng đo 1 frame.",
    ], accent=NAVY, size=13.5)
    add_card(s15, 7.05, 5.28, 5.83, 1.62, "Kết luận đo Profiling B3 (Ghim 1 lõi)", [
        ("Tổng overhead rất thấp: ", "0,167% – 2,108% thời gian CPU user."),
        ("RF siêu nhẹ: ", "CuSplitPredictor ≤ 0,065% (0,08–25,97 ms); Sobel chiếm 74,8%–98,0% overhead."),
    ], accent=GREEN, size=13.5)
    set_notes(s15, "Kiểm chứng đa frame 16 frame lặp 5 lần ghim lõi đạt +9,69% ± 0,48% với phương sai rất thấp. Đo profiling cho thấy tổng chi phí của hai module chỉ chiếm 0,17% đến 2,11%, riêng Random Forest chưa tới 0,065%.")

    # 16. SOTA
    s16 = new_content_slide(prs, "So sánh với các nghiên cứu tiên tiến (SOTA) & Thảo luận", "Chương 4", 16)
    add_table(s16, 0.50, 1.15, 12.33, 3.65,
              ["Phương pháp", "Nền tảng VTM", "Kỹ thuật chính", "ΔT TB (%)", "BD-Rate TB (%)"],
              [
                  ["Park & Kang (2019)", "VTM 4.0", "Context-based TT Pruning", "25,29–73,98%", "-0,04–+1,93%"],
                  ["Yang et al. (2020)", "VTM 2.0", "Decision Tree + Gradient", "62,46%", "+1,93%"],
                  ["Tissier et al. (2020)", "VTM 5.0 / 6.1", "CNN (64×64)", "51,0–51,5%", "+1,20–+1,45%"],
                  ["Saldanha et al. (2022)", "VTM 10.0", "Configurable LightGBM", "44,65% (35,2–61,3%)", "+1,32%"],
                  ["Đề xuất (34 chuỗi / 18 CTC / 4K / B1)", "VTM 23.0", "Sobel 10-bit + 12-Tree RF", "5,96 / 8,81 / 6,73 / 9,69%", "+0,70 / +0,73 / +0,11 / +0,98%"],
              ],
              col_widths=[3.1, 1.7, 2.8, 2.35, 2.38], font_size=12.5, highlight_row=4)
    add_card(s16, 0.50, 4.98, 12.33, 1.88, "Thảo luận khách quan", [
        ("Khác biệt baseline VTM 23.0: ", "VTM 23.0 đã bật sẵn 7 fast tools mặc định nên dư địa tốc độ hẹp hơn nhiều so với VTM 2.0–10.0."),
        ("Ưu tiên bảo toàn nén & gọn nhẹ: ", "Giữ BD-Rate luôn < 1% (+0,11% đến +0,98%), không cần CNN/GPU hay thư viện ngoài, bảo toàn Dual-Tree và bit-exact parity."),
    ], accent=NAVY, size=14)
    set_notes(s16, "So với các nghiên cứu trên VTM 2.0 đến 10.0, mức tăng tốc tuyệt đối của đồ án khiêm tốn hơn vì VTM 23.0 đã tích hợp sẵn 7 công cụ tăng tốc mặc định và mô hình mới dừng sớm trên khối 16/32. Tuy nhiên, framework đạt BD-Rate rất thấp và hoàn toàn zero-dependency.")

    # 17. Conclusion & Future
    s17 = new_content_slide(prs, "Kết luận, Hạn chế & Hướng phát triển", "Chương 5", 17)
    add_card(s17, 0.50, 1.18, 6.00, 5.65, "Kết quả đạt được", [
        ("Hai module bổ trợ hoàn chỉnh: ", "Sobel 10-bit thích ứng bảo toàn MPM + Random Forest 12 cây cân bằng 4 QP tách theo chuỗi (τ = 0,60)."),
        ("Tích hợp sạch trong VTM 23.0: ", "1 bản thực thi, 3 cờ CLI, 0 sửa CommonLib/DecoderLib, 16/16 bit-exact parity."),
        ("Hiệu năng kiểm chứng tin cậy: ", "+5,96% (34 chuỗi, +0,70% BD-Rate), +8,81% (18 CTC unseen, +0,73%), +6,73% (UHD 4K, +0,11%), +9,69% ± 0,48% (B1 16f), overhead ≤ 2,11%."),
    ], accent=GREEN, size=14.2)
    add_card(s17, 6.83, 1.18, 6.00, 5.65, "Hạn chế & Hướng phát triển tiếp theo", [
        ("Hạn chế hiện tại: ", "Mới dừng sớm NO_SPLIT ở 16×16–32×32 (chưa tỉa hướng BT/TT hoặc khối 64×64); ngưỡng τ cố định; chưa SIMD AVX2 cho Sobel; giới hạn All-Intra."),
        ("Hướng 1 — Tỉa hướng MTT: ", "Loại bỏ nhánh ngang/dọc (BTH/TTH vs BTV/TTV) để nâng tốc độ lên 25%–40%."),
        ("Hướng 2 — Ngưỡng thích ứng τ(QP): ", "Kết hợp ngữ cảnh RDO (bestCS->cost, độ sâu khối lân cận)."),
        ("Hướng 3 — Vector hóa AVX2 & Inter: ", "Tối ưu AVX2 cho vòng Sobel/RF và mở rộng sang RA/LDB."),
    ], accent=ORANGE, size=14.2)
    set_notes(s17, "Tóm lại, đồ án đã tích hợp thành công hai module tăng tốc sạch và ổn định vào VTM 23.0 với BD-Rate dưới 1%. Hướng phát triển tiếp theo là tỉa hướng MTT, mở rộng lên khối 64×64, vector hóa AVX2 và hỗ trợ cấu hình Inter-frame.")

    # 18. Thank you / Q&A
    s18 = prs.slides.add_slide(blank)
    add_rect(s18, 0, 0, 13.333, 7.5, fc=NAVY)
    add_rect(s18, 0, 0, 0.35, 7.5, fc=ORANGE)
    add_textbox(s18, 1.0, 2.0, 11.33, 1.2, "TRÂN TRỌNG CẢM ƠN!",
                size=40, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s18, 1.0, 3.3, 11.33, 1.0,
                "Kính mong nhận được ý kiến đóng góp và câu hỏi từ Quý Thầy Cô trong Hội đồng.",
                size=18, italic=True, color=RGBColor(0xD0, 0xE1, 0xF9), align=PP_ALIGN.CENTER)
    add_rect(s18, 3.2, 4.75, 6.93, 1.45, fc=RGBColor(0x16, 0x3A, 0x5C), ec=RGBColor(0x4A, 0x7C, 0xAA), radius=True)
    add_textbox(s18, 3.4, 4.90, 6.53, 1.15,
                "[HỌ VÀ TÊN SINH VIÊN]  —  [MSSV]\n"
                "Mã nguồn & Tài liệu: E:\\VVCSoftware_VTM\\document\\thesis\\",
                size=14.5, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    set_notes(s18, "Em xin chân thành cảm ơn quý thầy cô đã lắng nghe và rất mong nhận được các câu hỏi góp ý từ hội đồng ạ.")

    prs.save(OUT_PPTX)
    print(f"Saved: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
