import re
from collections import Counter

from constants import SKILL_LIBRARY, STOPWORDS


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def tokenize_words(text: str) -> list[str]:
    clean = re.sub(r"[^a-zA-Z0-9+#.\- ]", " ", text.lower())
    tokens = [token.strip(" .,-") for token in clean.split()]
    return [token for token in tokens if token and token not in STOPWORDS and len(token) > 1]


def extract_keywords(job_description: str) -> list[str]:
    normalized = normalize_text(job_description)
    words = tokenize_words(normalized)
    word_counts = Counter(words)

    unique_keywords = set(words)

    for phrase in SKILL_LIBRARY:
        if " " in phrase and phrase in normalized:
            unique_keywords.add(phrase)

    prioritized = sorted(
        unique_keywords,
        key=lambda keyword: (
            0 if keyword in SKILL_LIBRARY else 1,
            -word_counts.get(keyword, 1),
            keyword,
        ),
    )
    return prioritized[:40]


def match_keywords(resume_text: str, keywords: list[str]) -> tuple[list[str], list[str]]:
    normalized_resume = normalize_text(resume_text)
    resume_tokens = set(tokenize_words(normalized_resume))

    matched: list[str] = []
    missing: list[str] = []

    for keyword in keywords:
        if " " in keyword:
            if keyword in normalized_resume:
                matched.append(keyword)
            else:
                missing.append(keyword)
        else:
            if keyword in resume_tokens:
                matched.append(keyword)
            else:
                missing.append(keyword)

    return matched, missing


def calculate_match_score(matched_count: int, total_keywords: int) -> int:
    if total_keywords == 0:
        return 0
    return round((matched_count / total_keywords) * 100)


def suggest_missing_skills(missing_keywords: list[str], resume_text: str) -> list[str]:
    normalized_resume = normalize_text(resume_text)
    suggestions: list[str] = []
    for keyword in missing_keywords:
        if keyword in SKILL_LIBRARY and keyword not in normalized_resume:
            suggestions.append(keyword)
    return suggestions[:10]


def build_improve_resume_tips(missing_keywords: list[str], score: int) -> list[str]:
    tips = []

    if score < 40:
        tips.append("Add a clear professional summary aligned to the job title and domain.")
    if score < 70:
        tips.append("Rewrite recent experience bullets to mirror job-description keywords naturally.")
    if missing_keywords:
        sample = ", ".join(missing_keywords[:6])
        tips.append(f"Include relevant terms where truthful: {sample}.")
    tips.append("Quantify impact using metrics (%, revenue, time saved, users impacted).")
    tips.append("Group core skills in a dedicated 'Skills' section for easy ATS parsing.")
    tips.append("Use simple formatting and standard headings (Summary, Experience, Skills, Education).")

    return list(dict.fromkeys(tips))
