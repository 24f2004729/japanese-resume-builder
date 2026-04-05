"""
utils/ai_processor.py — Uses Groq API (FREE)
Free tier: 30 req/min, 14,400 req/day — no credit card, works in India
Get key: https://console.groq.com  → sign in → API Keys → Create
"""

import os
from dotenv import load_dotenv
load_dotenv()

from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL  = "llama-3.1-8b-instant"   # free, fast, great quality


def _ask(system: str, user: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        max_tokens=600,
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()


def _translate_section(section_name: str, text: str) -> str:
    if not text or not text.strip():
        return ""
    return _ask(
        "You are a Japanese resume expert. Translate the given text into formal "
        "polite Japanese using keigo (敬語). Output ONLY the Japanese text.",
        f"Section: {section_name}\n\n{text}"
    )

def _refine_english(text: str) -> str:
    if not text or not text.strip():
        return text
    return _ask(
        "Fix grammar and improve clarity of this resume text. "
        "Keep the same meaning. Output ONLY the improved text.",
        text
    )

def _generate_furigana(name: str) -> str:
    if not name.strip():
        return ""
    return _ask(
        "Convert this English name to Japanese Katakana (フリガナ). "
        "Output ONLY the Katakana characters, nothing else.",
        name
    )

def _self_pr(text: str) -> str:
    if not text.strip():
        return ""
    return _ask(
        "Write a 自己PR paragraph for a Japanese job application. "
        "Use formal keigo Japanese, be humble and sincere, 120-180 characters. "
        "Output ONLY the Japanese paragraph.",
        text
    )

def _motivation(company: str, reason: str) -> str:
    if not reason.strip():
        return ""
    return _ask(
        "Write a 志望動機 paragraph for a Japanese resume. "
        "Use formal keigo Japanese, 120-200 characters. "
        "Output ONLY the Japanese paragraph.",
        f"Company: {company or 'not specified'}\nReason: {reason}"
    )


def _extract_education(fd):
    items = []
    for i in range(4):
        inst = fd.get(f"edu_institution_{i}", "").strip()
        if not inst:
            continue
        items.append({
            "institution": inst,
            "degree":      fd.get(f"edu_degree_{i}", "").strip(),
            "from_year":   fd.get(f"edu_from_{i}", "").strip(),
            "to_year":     fd.get(f"edu_to_{i}", "").strip(),
            "notes":       fd.get(f"edu_notes_{i}", "").strip(),
        })
    return items

def _extract_work(fd):
    items = []
    for i in range(4):
        comp = fd.get(f"work_company_{i}", "").strip()
        if not comp:
            continue
        items.append({
            "company":   comp,
            "role":      fd.get(f"work_role_{i}", "").strip(),
            "from_date": fd.get(f"work_from_{i}", "").strip(),
            "to_date":   fd.get(f"work_to_{i}", "").strip(),
            "duties":    fd.get(f"work_duties_{i}", "").strip(),
        })
    return items


def process_resume_with_ai(form_data: dict) -> dict:
    name_en = form_data.get("name", "").strip()

    personal_en = {
        "name":     name_en,
        "dob":      form_data.get("dob", ""),
        "gender":   form_data.get("gender", ""),
        "phone":    form_data.get("phone", ""),
        "email":    form_data.get("email", ""),
        "address":  _refine_english(form_data.get("address", "")),
        "station":  form_data.get("nearest_station", ""),
        "linkedin": form_data.get("linkedin", ""),
    }
    personal_jp = {
        "name_furigana": _generate_furigana(name_en),
        "address_jp":    _translate_section("住所", personal_en["address"]),
        "station_jp":    _translate_section("最寄り駅", personal_en["station"]),
    }

    education_en = _extract_education(form_data)
    education_jp = [{
        **edu,
        "institution_jp": _translate_section("学校名", edu["institution"]),
        "degree_jp":      _translate_section("学部",   edu["degree"]),
        "notes_jp":       _translate_section("備考",   edu["notes"]),
    } for edu in education_en]

    work_en = _extract_work(form_data)
    work_jp = [{
        **job,
        "company_jp": _translate_section("会社名",  job["company"]),
        "role_jp":    _translate_section("役職",    job["role"]),
        "duties_jp":  _translate_section("業務内容", job["duties"]),
    } for job in work_en]

    skills_en = {
        "technical":      _refine_english(form_data.get("technical_skills", "")),
        "languages":      _refine_english(form_data.get("languages", "")),
        "certifications": _refine_english(form_data.get("certifications", "")),
        "computer":       _refine_english(form_data.get("computer_skills", "")),
    }
    skills_jp = {
        "technical_jp":      _translate_section("技術スキル", skills_en["technical"]),
        "languages_jp":      _translate_section("語学力",     skills_en["languages"]),
        "certifications_jp": _translate_section("資格・免許", skills_en["certifications"]),
        "computer_jp":       _translate_section("PCスキル",   skills_en["computer"]),
    }

    selfpr_raw     = form_data.get("self_pr", "")
    motivation_raw = form_data.get("motivation", "")
    target_company = form_data.get("target_company", "")

    return {
        "personal_en":   personal_en,
        "personal_jp":   personal_jp,
        "education_en":  education_en,
        "education_jp":  education_jp,
        "work_en":       work_en,
        "work_jp":       work_jp,
        "skills_en":     skills_en,
        "skills_jp":     skills_jp,
        "selfpr_en":     _refine_english(selfpr_raw),
        "selfpr_jp":     _self_pr(selfpr_raw),
        "motivation_en": _refine_english(motivation_raw),
        "motivation_jp": _motivation(target_company, motivation_raw),
        "target_company":target_company,
    }
