import re
import streamlit as st
from pypdf import PdfReader


# Common words that say nothing about skills
STOPWORDS = set(
    "a an and are as at be by for from have in is it of on or our that the "
    "this to we will with you your who can should must able good strong "
    "work working team role job candidate experience skills knowledge "
    "looking join requirements responsibilities preferred plus etc".split()
)


def keywords(text):
    """Return the meaningful words in a piece of text."""
    words = re.findall(r"[a-z][a-z0-9+#.\-]*", text.lower())
    cleaned = (w.rstrip(".-") for w in words)
    return {w for w in cleaned if len(w) > 1 and w not in STOPWORDS}


st.title("Resume Analyzer")
st.write("See which words from a job description are missing from your resume.")

resume = st.file_uploader("Upload your resume (PDF)", type="pdf")
job = st.text_area("Paste the job description", height=200)

if st.button("Analyze resume"):
    if not resume or not job.strip():
        st.warning("Upload a resume and paste a job description first.")
        st.stop()

    text = " ".join(page.extract_text()
                    or "" for page in PdfReader(resume).pages)
    if not text.strip():
        st.error(
            "No text found in this PDF. Export it from a text editor, not as a scan.")
        st.stop()

    wanted = keywords(job)
    if not wanted:
        st.warning("No keywords found. Paste a fuller job description.")
        st.stop()

    found = wanted & keywords(text)
    missing = wanted - found

    st.metric("Keyword match", f"{len(found) / len(wanted):.0%}")
    st.subheader("Found in your resume")
    st.write(", ".join(sorted(found)) or "None yet")
    st.subheader("Missing")
    st.write(", ".join(sorted(missing)) or "Nothing missing")
    st.caption("This is a simple word match, not a real ATS score.")
