"""
utils/pdf_generator.py
======================
Generates PDF using ReportLab — works on Windows/Mac/Linux
with zero system dependencies.
"""

import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
import datetime, os

# ── Try to register a Japanese-capable font ──────────────────────────────────
# Falls back to Helvetica if no CJK font found (Latin characters still work)
JP_FONT = "Helvetica"
JP_FONT_BOLD = "Helvetica-Bold"

_candidate_fonts = [
    # Windows
    ("C:/Windows/Fonts/msgothic.ttc",  "MSGothic"),
    ("C:/Windows/Fonts/meiryo.ttc",    "Meiryo"),
    ("C:/Windows/Fonts/YuGothR.ttc",   "YuGothic"),
    # Linux
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "NotoSansCJK"),
    ("/usr/share/fonts/truetype/noto/NotoSansCJKjp-Regular.otf", "NotoSansCJK"),
    # macOS
    ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", "Hiragino"),
]

for _path, _name in _candidate_fonts:
    if os.path.exists(_path):
        try:
            pdfmetrics.registerFont(TTFont(_name, _path))
            JP_FONT      = _name
            JP_FONT_BOLD = _name
            break
        except Exception:
            continue

# ── Colour palette ─────────────────────────────────────────────────────────
INK      = colors.HexColor("#1a1410")
CRIMSON  = colors.HexColor("#a0202b")
PARCHMENT= colors.HexColor("#f2ede3")
LINE     = colors.HexColor("#e0d8ce")
WARM_GREY= colors.HexColor("#7a6f68")
WHITE    = colors.white


def generate_pdf(result: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm,
        topMargin=16*mm,  bottomMargin=16*mm,
    )

    W = A4[0] - 36*mm   # usable width

    # ── Styles ────────────────────────────────────────────────────────────
    def style(name, font=JP_FONT, size=9, leading=14, color=INK,
              align=TA_LEFT, bold=False, space_before=0, space_after=2):
        return ParagraphStyle(
            name,
            fontName=JP_FONT_BOLD if bold else font,
            fontSize=size,
            leading=leading,
            textColor=color,
            alignment=align,
            spaceBefore=space_before,
            spaceAfter=space_after,
        )

    S = {
        "title":    style("title",    size=18, leading=22, align=TA_CENTER, bold=True, space_after=2),
        "date":     style("date",     size=8,  leading=10, color=WARM_GREY, align=TA_RIGHT),
        "sec_hdr":  style("sec_hdr",  size=9,  leading=12, color=WHITE,  bold=True),
        "label":    style("label",    size=8,  leading=11, color=WARM_GREY),
        "value":    style("value",    size=9,  leading=13),
        "name_big": style("name_big", size=14, leading=18, bold=True),
        "entry_co": style("entry_co", size=9,  leading=13, bold=True),
        "entry_sub":style("entry_sub",size=8,  leading=11, color=WARM_GREY),
        "body":     style("body",     size=8.5,leading=13),
        "prose":    style("prose",    size=9,  leading=15, space_before=2),
    }

    story = []

    def section_header(text_en, text_jp):
        data = [[Paragraph(f"{text_en}　{text_jp}", S["sec_hdr"])]]
        t = Table(data, colWidths=[W])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), INK),
            ("TOPPADDING",    (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
            ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ]))
        story.append(t)
        story.append(Spacer(1, 2*mm))

    def info_row(label, value):
        if not value:
            return
        data = [[Paragraph(label, S["label"]), Paragraph(str(value), S["value"])]]
        t = Table(data, colWidths=[30*mm, W-30*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (0,0), PARCHMENT),
            ("GRID",          (0,0), (-1,-1), 0.5, LINE),
            ("TOPPADDING",    (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ("LEFTPADDING",   (0,0), (-1,-1), 6),
            ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ]))
        story.append(t)

    # ── TITLE ──────────────────────────────────────────────────────────────
    story.append(Paragraph("履　歴　書", S["title"]))
    story.append(HRFlowable(width=W, thickness=1.5, color=INK))
    story.append(Paragraph(
        datetime.date.today().strftime("%Y年%m月%d日 現在"),
        S["date"]
    ))
    story.append(Spacer(1, 3*mm))

    # ── PERSONAL INFO ──────────────────────────────────────────────────────
    section_header("Personal Information", "基本情報")
    pe = result.get("personal_en", {})
    pj = result.get("personal_jp", {})

    info_row("氏名 / Name",       pe.get("name",""))
    info_row("フリガナ",            pj.get("name_furigana",""))
    info_row("生年月日 / DOB",     pe.get("dob",""))

    gender_map = {"Male":"男性 Male","Female":"女性 Female"}
    info_row("性別 / Gender",      gender_map.get(pe.get("gender",""),""))
    info_row("電話 / Phone",       pe.get("phone",""))
    info_row("メール / Email",     pe.get("email",""))
    info_row("住所 / Address",     pj.get("address_jp","") or pe.get("address",""))
    info_row("最寄り駅 / Station", pj.get("station_jp","") or pe.get("station",""))
    info_row("LinkedIn",           pe.get("linkedin",""))

    story.append(Spacer(1, 4*mm))

    # ── EDUCATION ─────────────────────────────────────────────────────────
    edu_jp = result.get("education_jp", [])
    if edu_jp:
        section_header("Education", "学歴")
        for edu in edu_jp:
            dates = f"{edu.get('from_year','')} — {edu.get('to_year','')}"
            inst  = edu.get("institution_jp","") or edu.get("institution","")
            deg   = edu.get("degree_jp","")      or edu.get("degree","")
            notes = edu.get("notes_jp","")        or edu.get("notes","")
            row = [[
                Paragraph(dates, S["entry_sub"]),
                Paragraph(inst,  S["entry_co"]),
            ]]
            t = Table(row, colWidths=[28*mm, W-28*mm])
            t.setStyle(TableStyle([
                ("GRID",          (0,0),(-1,-1), 0.5, LINE),
                ("BACKGROUND",    (0,0),(0,-1),  PARCHMENT),
                ("TOPPADDING",    (0,0),(-1,-1), 3),
                ("BOTTOMPADDING", (0,0),(-1,-1), 3),
                ("LEFTPADDING",   (0,0),(-1,-1), 6),
                ("VALIGN",        (0,0),(-1,-1), "TOP"),
            ]))
            story.append(t)
            if deg:
                story.append(Paragraph(f"　{deg}", S["body"]))
            if notes:
                story.append(Paragraph(f"　{notes}", S["entry_sub"]))
        story.append(Spacer(1, 4*mm))

    # ── WORK EXPERIENCE ────────────────────────────────────────────────────
    work_jp = result.get("work_jp", [])
    if work_jp:
        section_header("Work Experience", "職歴")
        for job in work_jp:
            dates   = f"{job.get('from_date','')} 〜 {job.get('to_date','')}"
            company = job.get("company_jp","") or job.get("company","")
            role    = job.get("role_jp","")    or job.get("role","")
            duties  = job.get("duties_jp","")  or job.get("duties","")

            row = [[
                Paragraph(dates,   S["entry_sub"]),
                Paragraph(company, S["entry_co"]),
                Paragraph(role,    S["entry_sub"]),
            ]]
            t = Table(row, colWidths=[28*mm, W*0.45, W*0.35-28*mm])
            t.setStyle(TableStyle([
                ("GRID",          (0,0),(-1,-1), 0.5, LINE),
                ("BACKGROUND",    (0,0),(0,-1),  PARCHMENT),
                ("TOPPADDING",    (0,0),(-1,-1), 3),
                ("BOTTOMPADDING", (0,0),(-1,-1), 3),
                ("LEFTPADDING",   (0,0),(-1,-1), 6),
                ("VALIGN",        (0,0),(-1,-1), "TOP"),
            ]))
            story.append(t)
            if duties:
                story.append(Paragraph(f"　{duties}", S["body"]))
            story.append(Spacer(1, 1*mm))
        story.append(Spacer(1, 3*mm))

    # ── SKILLS ─────────────────────────────────────────────────────────────
    sj = result.get("skills_jp", {})
    se = result.get("skills_en", {})
    skills_rows = [
        ("技術スキル / Technical",    sj.get("technical_jp","")      or se.get("technical","")),
        ("語学力 / Languages",        sj.get("languages_jp","")      or se.get("languages","")),
        ("資格・免許 / Certs",        sj.get("certifications_jp","") or se.get("certifications","")),
        ("PCスキル / Computer",       sj.get("computer_jp","")       or se.get("computer","")),
    ]
    has_skills = any(v for _, v in skills_rows)
    if has_skills:
        section_header("Skills & Qualifications", "スキル・資格")
        for lbl, val in skills_rows:
            if val:
                info_row(lbl, val)
        story.append(Spacer(1, 4*mm))

    # ── SELF PR ────────────────────────────────────────────────────────────
    selfpr = result.get("selfpr_jp","") or result.get("selfpr_en","")
    if selfpr:
        section_header("Self-PR", "自己PR")
        story.append(Paragraph(selfpr, S["prose"]))
        story.append(Spacer(1, 4*mm))

    # ── MOTIVATION ─────────────────────────────────────────────────────────
    motivation = result.get("motivation_jp","") or result.get("motivation_en","")
    company    = result.get("target_company","")
    if motivation:
        hdr = f"Motivation — {company}" if company else "Motivation"
        section_header(hdr, "志望動機")
        story.append(Paragraph(motivation, S["prose"]))
        story.append(Spacer(1, 4*mm))

    # ── FOOTER NOTE ───────────────────────────────────────────────────────
    story.append(HRFlowable(width=W, thickness=0.5, color=LINE))
    story.append(Paragraph(
        "本履歴書は Japanese Resume Builder (AI-Powered) にて作成",
        style("footer", size=7, color=WARM_GREY, align=TA_RIGHT)
    ))

    doc.build(story)
    return buffer.getvalue()
