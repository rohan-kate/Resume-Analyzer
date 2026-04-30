import streamlit as st

from analyzer import (
    build_improve_resume_tips,
    calculate_match_score,
    extract_keywords,
    match_keywords,
    suggest_missing_skills,
)
from resume_io import build_enhanced_docx_file, extract_text_from_uploaded_resume


def render_analyzer_tab() -> None:
    col1, col2 = st.columns(2)

    with col1:
        uploaded_resume = st.file_uploader(
            "Upload Resume File (Laptop/PC/Mobile)",
            type=["txt", "pdf", "docx"],
            help="You can upload from your local device storage.",
            key="resume_upload_general",
        )

        if "resume_input" not in st.session_state:
            st.session_state["resume_input"] = ""

        if "last_uploaded_resume_name" not in st.session_state:
            st.session_state["last_uploaded_resume_name"] = ""

        if uploaded_resume and uploaded_resume.name != st.session_state["last_uploaded_resume_name"]:
            extracted_resume_text = extract_text_from_uploaded_resume(uploaded_resume)
            if extracted_resume_text.strip():
                st.session_state["resume_input"] = extracted_resume_text
                st.session_state["last_uploaded_resume_name"] = uploaded_resume.name
                st.success(f"Imported resume text from `{uploaded_resume.name}`.")
            else:
                st.warning("Could not extract text from this file. Please paste text manually.")

        resume_input = st.text_area(
            "Paste or Edit Resume Text",
            placeholder="Paste your full resume text here or upload a file above...",
            height=300,
            key="resume_input",
        )

    with col2:
        jd_input = st.text_area(
            "Paste Job Description",
            placeholder="Paste the target job description here...",
            height=300,
            key="jd_input_general",
        )

    analyze = st.button("Analyze Resume", key="analyze_general")

    if analyze:
        if not resume_input.strip() or not jd_input.strip():
            st.error("Please provide both resume text and job description.")
            return

        keywords = extract_keywords(jd_input)
        matched, missing = match_keywords(resume_input, keywords)
        score = calculate_match_score(len(matched), len(keywords))
        skill_suggestions = suggest_missing_skills(missing, resume_input)
        improve_tips = build_improve_resume_tips(missing, score)

        st.subheader("Results")
        st.metric("Match Score", f"{score}%")
        st.progress(score / 100)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Matched Keywords")
            st.write(", ".join(matched) if matched else "No strong keyword matches found yet.")

        with c2:
            st.markdown("### Missing Keywords")
            st.write(", ".join(missing) if missing else "Great! No major keyword gaps detected.")

        st.markdown("### Skill Suggestions")
        st.write(
            ", ".join(skill_suggestions)
            if skill_suggestions
            else "No additional core skill suggestions based on current analysis."
        )

        st.markdown("### Improve Resume Suggestions")
        for tip in improve_tips:
            st.write(f"- {tip}")


def render_docx_enhancer_tab() -> None:
    st.subheader("DOCX Resume Enhancer")
    st.caption(
        "Upload your .docx resume and job description. The tool injects missing JD keywords "
        "into your existing sections (Skills/Experience/Summary/Projects) and returns DOCX."
    )

    uploaded_docx_resume = st.file_uploader(
        "Upload Resume (.docx only)",
        type=["docx"],
        key="docx_enhancer_upload",
    )
    jd_input_enhancer = st.text_area(
        "Paste Job Description",
        placeholder="Paste company job description here...",
        height=220,
        key="jd_input_docx_enhancer",
    )

    enhance_docx = st.button("Enhance and Generate 100% Match DOCX", key="enhance_docx_btn")

    if enhance_docx:
        if uploaded_docx_resume is None:
            st.error("Please upload resume in DOCX file.")
            return

        if not jd_input_enhancer.strip():
            st.error("Please paste the job description.")
            return

        original_resume_text = extract_text_from_uploaded_resume(uploaded_docx_resume)
        keywords = extract_keywords(jd_input_enhancer)
        matched, missing = match_keywords(original_resume_text, keywords)

        uploaded_docx_resume.seek(0)
        enhanced_docx_data, enhanced_text = build_enhanced_docx_file(uploaded_docx_resume, missing)

        enhanced_matched, enhanced_missing = match_keywords(enhanced_text, keywords)
        enhanced_score = calculate_match_score(len(enhanced_matched), len(keywords))

        st.success("Enhanced DOCX is ready.")
        st.metric("Enhanced Match Score", f"{enhanced_score}%")
        st.write(
            f"Before: {len(matched)}/{len(keywords)} matched | "
            f"After: {len(enhanced_matched)}/{len(keywords)} matched"
        )
        if enhanced_missing:
            st.warning("Some keywords are still not matched due to extraction limitations.")

        st.download_button(
            label="Download Enhanced Resume (.docx)",
            data=enhanced_docx_data,
            file_name="enhanced_resume_100_percent_jd_match.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )


def render_tutorial_tab() -> None:
    st.subheader("How to Use This AI Resume Tool")
    st.caption("Follow these steps to get the best ATS score and a stronger resume.")

    st.markdown("### Step 1: Prepare your resume")
    st.write(
        "Keep your resume updated with your latest experience, projects, skills, and achievements."
    )
    st.write("Use clear section headings like Summary, Skills, Experience, Projects, and Education.")

    st.markdown("### Step 2: Use Analyzer tab")
    st.write("Go to the Analyzer tab.")
    st.write("Upload your resume file (`.txt`, `.pdf`, or `.docx`) or paste resume text manually.")
    st.write("Paste the target job description in the right-side input box.")

    st.markdown("### Step 3: Click Analyze Resume")
    st.write("Press **Analyze Resume** to generate ATS-style results.")
    st.write("Review Match Score, Matched Keywords, Missing Keywords, and suggestions.")

    st.markdown("### Step 4: Improve your resume")
    st.write("Add missing but truthful keywords naturally in your summary and experience bullets.")
    st.write("Use measurable impact in bullets, like percentages, revenue, or time saved.")
    st.write("Avoid keyword stuffing. Keep language natural and role-specific.")

    st.markdown("### Step 5: Use DOCX Enhancer (optional)")
    st.write("Open the DOCX Enhancer tab if you want an auto-enhanced version.")
    st.write("Upload your `.docx` resume and paste the same job description.")
    st.write("Click **Enhance and Generate 100% Match DOCX** and download the output file.")

    st.markdown("### Step 6: Final quality check")
    st.write("Read the enhanced resume and remove anything that is not accurate.")
    st.write("Ensure dates, role names, and skills are truthful and consistent.")
    st.write("Save final resume as PDF for most job portals.")

    st.info(
        "Tip: Run this process for each new job description to customize your resume every time."
    )


def render_bottom_privacy_section() -> None:
    st.divider()
    st.subheader("Privacy Policy")
    st.write(
        "Your resume and job description are used only for analysis in the current app session. "
        "This app does not intentionally store, sell, or share your personal data."
    )


def render_footer_note() -> None:
    st.markdown(
        "<div style='text-align:center; margin-top: 1rem; margin-bottom: 0.5rem;'>"
        "Built with passion. Optimized for your next big opportunity."
        "</div>",
        unsafe_allow_html=True,
    )


def render_full_privacy_policy_page() -> None:
    st.title("Privacy Policy")
    st.markdown(
        """
**Last Updated:** April 30, 2026

## 1. Introduction

Welcome to our AI Resume Builder ("we", "our", or "us"). This Privacy Policy explains how we collect, use, and protect your information when you use our application, which includes features such as resume creation, job description analysis, keyword suggestions, and ATS (Applicant Tracking System) score evaluation.

---

## 2. Information We Collect

### a. Personal Information

* Name, email address, and contact details (if provided)
* Resume content (education, experience, skills, etc.)
* Job descriptions uploaded or entered by users

### b. Usage Data

* Interaction with features (resume builder, ATS scoring, keyword suggestions)
* Device type, browser type, and basic analytics

### c. Uploaded Content

* Files such as resumes (PDF, DOCX)
* Job descriptions for analysis

---

## 3. How We Use Your Information

We use your data to:

* Generate and improve resumes using AI
* Analyze job descriptions and calculate ATS compatibility scores
* Suggest missing keywords and optimize resume content
* Enhance user experience and application performance
* Provide support and improve our services

---

## 4. ATS Score & AI Processing

* Our ATS scoring feature evaluates resumes based on keyword matching, formatting, and relevance to job descriptions
* Results are **indicative only** and do not guarantee job selection or interview outcomes
* AI-generated suggestions are automated and may require user review

---

## 5. Data Storage & Security

* We implement industry-standard security measures to protect your data
* Your data is stored securely and access is restricted
* We do not sell or rent your personal information to third parties

---

## 6. Data Sharing

We may share data only in the following cases:

* With trusted service providers (for hosting, analytics, etc.)
* When required by law or legal processes
* To prevent fraud or misuse of the platform

---

## 7. Data Retention

* We retain your data only as long as necessary to provide our services
* Users may request deletion of their data at any time

---

## 8. Your Rights

You have the right to:

* Access your personal data
* Request correction or deletion
* Withdraw consent at any time

---

## 9. Cookies & Tracking

* We may use cookies to improve user experience
* Users can disable cookies via browser settings

---

## 10. Third-Party Services

Our application may integrate with third-party tools (e.g., analytics, hosting). These services have their own privacy policies.

---

## 11. Changes to This Policy

We may update this Privacy Policy periodically. Changes will be reflected with an updated date.

---

## 12. Contact Us

If you have any questions or concerns, contact us at:
📧 roney1773@gmail.com

---

## ⚠️ Disclaimer

This tool provides AI-based resume suggestions and ATS scoring for guidance purposes only. It does not guarantee job placement, interview selection, or hiring outcomes.
"""
    )


def render_fixed_footer() -> None:
    st.markdown(
        """
<style>
.fixed-footer {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    background: #0e1117;
    border-top: 1px solid #2a2d35;
    padding: 10px 16px;
    text-align: center;
    z-index: 9999;
}
.fixed-footer a {
    color: #4da3ff;
    text-decoration: none;
    margin-left: 8px;
}
.fixed-footer a:hover {
    text-decoration: underline;
}
.main .block-container {
    padding-bottom: 80px;
}
</style>
<div class="fixed-footer">
    All rights reserved.
    <a href="?page=privacy-policy" target="_blank">Privacy Policy</a>
</div>
""",
        unsafe_allow_html=True,
    )
