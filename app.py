import html
import re
import pdfplumber
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Venumna inga innum skills add pannalaam
SKILLS = ["python", "java", "c++", "sql", "html", "css", "javascript", "react",
          "machine learning", "deep learning", "nlp", "computer vision",
          "data analysis", "data visualization", "statistics", "pandas", "numpy",
          "scikit-learn", "tensorflow", "pytorch", "power bi", "tableau",
          "excel", "git", "docker", "aws", "flask", "django", "streamlit",
          "communication", "teamwork"]

def read_pdf(file):
    with pdfplumber.open(file) as pdf:
        return " ".join(page.extract_text() or "" for page in pdf.pages)

def clean(text):
    text = re.sub(r"[^a-z0-9+#\- ]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()

def find_skills(text):
    return {s for s in SKILLS
            if re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9+#])", text)}

def analyse(resume, jd):
    resume, jd = clean(resume), clean(jd)
    tfidf = TfidfVectorizer(stop_words="english").fit_transform([resume, jd])
    text_score = cosine_similarity(tfidf[0], tfidf[1])[0][0]
    have, need = find_skills(resume), find_skills(jd)
    if need:
        # 70% skill match + 30% text similarity
        score = 0.7 * len(have & need) / len(need) + 0.3 * text_score
    else:
        score = text_score
    return round(score * 100, 1), sorted(have & need), sorted(need - have)

st.set_page_config(page_title="Resume Screener", page_icon="📄")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&family=Playfair+Display:wght@600&display=swap');
[data-testid="stApp"] {background: radial-gradient(circle at 15% 10%, #12355b, transparent 50%),
    radial-gradient(circle at 90% 90%, #0b3a53, transparent 50%), #0a0f1e;
    color: #e6f4ff; font-family: 'Poppins', sans-serif;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stApp"] label p, .card, .hero p {font-family: 'Poppins', sans-serif;}
[data-testid="stApp"] label p {color: #9bdcff; font-weight: 600;}
.hero {text-align: center; padding: 10px 0 24px;}
.hero h1 {font-family: 'Playfair Display', serif; font-size: 3rem; padding: 0; margin: 0;
    background: linear-gradient(90deg, #7dd3fc, #38bdf8); -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;}
.hero p {color: #a9c3dc; font-weight: 300; margin-top: 6px;}
[data-testid="stFileUploaderDropzone"], [data-testid="stTextArea"] textarea {
    background: #121c33 !important; color: #e6f4ff !important;}
[data-testid="stFileUploaderDropzone"] {border: 2px dashed #38bdf8; border-radius: 18px;}
[data-testid="stTextArea"] [data-baseweb="textarea"] {border: 1px solid #2b5a80; border-radius: 18px;
    overflow: hidden; background: #121c33;}
[data-testid="stElementContainer"]:has(.stButton) {width: 100% !important;}
.stButton {width: 100% !important; display: flex; justify-content: center;}
.stButton button {background: linear-gradient(90deg, #38bdf8, #7dd3fc); color: #07111f; border: none; font-weight: 600;
    border-radius: 30px; padding: 10px 52px; box-shadow: 0 8px 20px rgba(56,189,248,.35);}
.stButton button:hover {color: #07111f; transform: translateY(-2px);}
.card {background: rgba(18,28,51,.92); color: #e6f4ff; border: 1px solid #1f3b5c; padding: 22px 26px; border-radius: 22px;
    margin-top: 18px; box-shadow: 0 10px 30px rgba(0,0,0,.4);}
.bar {background: #22304f; border-radius: 10px; height: 10px; margin: 8px 0 16px;}
.bar div {height: 10px; border-radius: 10px;}
.tag {display: inline-block; padding: 4px 14px; border-radius: 20px; margin: 3px; font-size: .85rem;}
.yes {background: #0c3b57; color: #9be1ff;}
.no {background: #3b1f33; color: #ffb3cb;}
[data-testid="stApp"] h3 {font-family: 'Poppins', sans-serif;}
[data-testid="stFileUploaderDropzone"] *, [data-testid="stHeader"] * {color: #cfeaff !important;}
[data-testid="stFileUploaderDropzone"] button {background: #1b2a4a; border-color: #38bdf8;}
[data-testid="stTextArea"] textarea {caret-color: #7dd3fc;}
[data-testid="stFileChip"], [data-testid="stFileUploaderFile"] {background: #1b2a4a !important;}
</style>
<div class="hero"><h1>Resume Screener</h1><p>✨ Find the right match, beautifully ✨</p></div>""",
            unsafe_allow_html=True)

def tags(skills, kind):
    return "".join(f'<span class="tag {kind}">{html.escape(s)}</span>' for s in skills) or "-"
files = st.file_uploader("Resume PDF upload pannunga", type="pdf",
                         accept_multiple_files=True)
jd = st.text_area("Job description paste pannunga", height=200)

if st.button("Analyse"):
    if not files or not jd.strip():
        st.warning("Resume-um job description-um rendum venum")
    else:
        results = []
        for f in files:
            text = read_pdf(f)
            if not text.strip():
                st.error(f"{f.name}: text edukka mudiyala (scanned PDF-a irukkalaam)")
                continue
            results.append((f.name, *analyse(text, jd)))
        for name, score, matched, missing in sorted(results, key=lambda r: -r[1]):
            color = "#38bdf8" if score >= 50 else "#fbbf24" if score >= 30 else "#fb7185"
            st.markdown(
                f'<div class="card"><h3 style="color:{color}">{html.escape(name)}: {score}%</h3>'
                f'<div class="bar"><div style="width:{min(score, 100)}%;background:{color}"></div></div>'
                f'<p><b>✅ Irukkura skills:</b><br>{tags(matched, "yes")}</p>'
                f'<p><b>❌ Illaadha skills:</b><br>{tags(missing, "no")}</p></div>',
                unsafe_allow_html=True)
