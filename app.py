import streamlit as st
from ui_tabs import (
    render_analyzer_tab,
    render_docx_enhancer_tab,
    render_fixed_footer,
    render_footer_note,
    render_full_privacy_policy_page,
    render_tutorial_tab,
)


st.set_page_config(
    page_title="Resume Analyzer - Mini ATS",
    page_icon="ai-resume-builder-future.webp",
    layout="wide",
)

if st.query_params.get("page") == "privacy-policy":
    render_full_privacy_policy_page()
    render_fixed_footer()
    st.stop()

st.title("📄 Resume Analyzer (Mini ATS Tool)")
st.write("Compare your resume against a job description and get ATS-style feedback.")

tab1, tab2, tab3 = st.tabs(
    ["Analyzer", "DOCX Enhancer (New Page Tab)", "Guide & Tutorial"]
)

with tab1:
    render_analyzer_tab()

with tab2:
    render_docx_enhancer_tab()

with tab3:
    render_tutorial_tab()

render_footer_note()
render_fixed_footer()
