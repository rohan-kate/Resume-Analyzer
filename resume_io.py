from io import BytesIO

from docx import Document
from pypdf import PdfReader

from analyzer import normalize_text
from constants import SECTION_ALIASES, SKILL_LIBRARY, SOFT_SKILL_KEYWORDS


def extract_text_from_uploaded_resume(uploaded_file) -> str:
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".txt"):
        return uploaded_file.getvalue().decode("utf-8", errors="ignore")

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()

    if file_name.endswith(".docx"):
        document = Document(uploaded_file)
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text]
        return "\n".join(paragraphs).strip()

    return ""


def detect_resume_section(paragraph_text: str) -> str | None:
    text = normalize_text(paragraph_text).replace(":", "")
    for section_name, aliases in SECTION_ALIASES.items():
        if text in aliases:
            return section_name
    return None


def pick_target_section(keyword: str, available_sections: set[str]) -> str:
    keyword_norm = normalize_text(keyword)

    if keyword_norm in SOFT_SKILL_KEYWORDS:
        for section in ["summary", "experience", "projects", "skills"]:
            if section in available_sections:
                return section
    elif keyword_norm in SKILL_LIBRARY:
        for section in ["skills", "projects", "experience", "summary"]:
            if section in available_sections:
                return section
    else:
        for section in ["experience", "projects", "skills", "summary"]:
            if section in available_sections:
                return section

    return "general"


def build_enhanced_docx_file(uploaded_docx, missing_keywords: list[str]) -> tuple[bytes, str]:
    document = Document(uploaded_docx)
    section_content_indices: dict[str, list[int]] = {"general": []}
    section_heading_indices: dict[str, int] = {}
    current_section = "general"

    for idx, paragraph in enumerate(document.paragraphs):
        paragraph_text = paragraph.text.strip()
        if not paragraph_text:
            continue

        detected_section = detect_resume_section(paragraph_text)
        if detected_section:
            current_section = detected_section
            section_content_indices.setdefault(current_section, [])
            section_heading_indices[current_section] = idx
            continue

        section_content_indices.setdefault(current_section, []).append(idx)

    keywords_by_section: dict[str, list[str]] = {}
    available_sections = set(section_content_indices.keys()) | set(section_heading_indices.keys())
    for keyword in missing_keywords:
        target_section = pick_target_section(keyword, available_sections)
        keywords_by_section.setdefault(target_section, []).append(keyword)

    for section, keywords in keywords_by_section.items():
        deduped_keywords = list(dict.fromkeys(keywords))
        if not deduped_keywords:
            continue

        target_idx = None
        if section_content_indices.get(section):
            target_idx = section_content_indices[section][0]
        elif section_heading_indices.get(section) is not None:
            target_idx = section_heading_indices[section]
        elif section_content_indices.get("general"):
            target_idx = section_content_indices["general"][0]

        if target_idx is None:
            continue

        target_paragraph = document.paragraphs[target_idx]
        existing_text = target_paragraph.text.strip()
        keyword_text = ", ".join(deduped_keywords)
        target_paragraph.text = f"{existing_text} | {keyword_text}" if existing_text else keyword_text

    enhanced_text = "\n".join(
        paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()
    )

    output = BytesIO()
    document.save(output)
    output.seek(0)
    return output.getvalue(), enhanced_text
