import streamlit as st

from utils import (
    extract_text_from_pdf,
    extract_skills_tools_roles,
    recommend_role,
    suggest_missing_skills_ai_ml,
    score_resume,
)


st.set_page_config(page_title="Smart Resume Analyzer", layout="wide", initial_sidebar_state="expanded")

_CSS = """
<style>
:root{--accent:#4f46e5;--muted:#6b7280;--card:#ffffff;--bg:#f8fafc}
body { background-color: var(--bg); }
.app-header{display:flex;align-items:center;gap:16px}
.app-title{font-size:30px;font-weight:700;margin:0}
.app-sub{color:var(--muted);margin-top:4px}
.card{background:var(--card);padding:16px;border-radius:10px;box-shadow:0 2px 8px rgba(15,23,42,0.06);}
.badge{display:inline-block;padding:6px 10px;margin:4px;border-radius:999px;background:#eef2ff;color:#312e81;font-weight:600;font-size:13px}
.tool-badge{background:#f0fdf4;color:#14532d}
.section-title{font-size:18px;font-weight:650;margin-bottom:8px}
.muted{color:var(--muted)}
.big-score{font-size:28px;font-weight:700;color:var(--accent)}
.upload-box{border:2px dashed #e6edf3;padding:18px;border-radius:8px;text-align:center}
</style>
"""

st.markdown(_CSS, unsafe_allow_html=True)

# Inline SVG images (simple, scalable illustrations)
HERO_SVG = '''
<svg width="100%" height="140" viewBox="0 0 800 140" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="g" x1="0" x2="1">
      <stop offset="0" stop-color="#4f46e5"/>
      <stop offset="1" stop-color="#06b6d4"/>
    </linearGradient>
  </defs>
  <rect rx="12" width="800" height="140" fill="url(#g)" />
  <g fill="#fff" font-family="sans-serif" font-weight="700">
    <text x="36" y="52" font-size="24">Smart Resume Analyzer</text>
    <text x="36" y="86" font-size="14" opacity="0.95">Analyze resumes, extract skills, and get role recommendations instantly.</text>
  </g>
</svg>
'''

ILLUSTRATION_SVG = '''
<svg width="100%" height="160" viewBox="0 0 600 160" xmlns="http://www.w3.org/2000/svg">
  <rect width="600" height="160" rx="8" fill="#fff" />
  <g transform="translate(20,20)" fill="#111827">
    <circle cx="60" cy="60" r="36" fill="#eef2ff" stroke="#c7d2fe" />
    <rect x="120" y="18" width="400" height="24" rx="6" fill="#f1f5f9" />
    <rect x="120" y="54" width="320" height="18" rx="6" fill="#f8fafc" />
    <rect x="120" y="84" width="200" height="18" rx="6" fill="#f8fafc" />
  </g>
</svg>
'''

def render_svg(svg_str):
    st.markdown(svg_str, unsafe_allow_html=True)


def render_home():
    st.markdown('<div style="display:flex;gap:18px;align-items:center">', unsafe_allow_html=True)
    st.markdown('<div style="flex:1">', unsafe_allow_html=True)
    render_svg(HERO_SVG)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div style="width:320px">', unsafe_allow_html=True)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Features</div>', unsafe_allow_html=True)
    st.markdown('<ul class="muted"><li>Fast resume parsing (PDF)</li><li>Skills & tools extraction</li><li>Role recommendation & scoring</li><li>Actionable suggestions</li></ul>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_samples():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Sample Resumes</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, c in enumerate(cols):
        with c:
            st.image("data:image/svg+xml;utf8," + ILLUSTRATION_SVG, use_column_width=True)
            st.markdown(f'**Sample Resume {i+1}**')
            sample_text = "Name: Jane Doe\nRole: Data Science Intern\nSkills: Python, Pandas, sklearn, SQL\nProjects: ..."
            st.download_button(label="Download TXT", data=sample_text, file_name=f"sample_resume_{i+1}.txt")
    st.markdown('</div>', unsafe_allow_html=True)


def render_about():
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">About</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">This tool extracts skills, tools and suggests roles based on resume content. Designed for students and early-career applicants.</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
    st.image("data:image/svg+xml;utf8," + ILLUSTRATION_SVG, use_column_width=False)
    st.markdown('</div>', unsafe_allow_html=True)


def render_analyze():
    # Keep analyze UI similar to previous but inside a page function
    with st.container():
        left, right = st.columns([2, 3])

        with left:
            st.markdown('<div class="card upload-box">', unsafe_allow_html=True)
            uploaded = st.file_uploader("Upload your resume (PDF)", type=["pdf"], key="analyze_uploader")
            st.markdown('<div class="muted">Supported: PDF. Max size: 5MB</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with right:
            results = st.empty()

    if uploaded is not None:
        with st.spinner("Extracting text..."):
            text = extract_text_from_pdf(uploaded)

        skills, tools, explicit_roles = extract_skills_tools_roles(text)

        with results.container():
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Resume preview</div>', unsafe_allow_html=True)
            if len(text) > 2000:
                st.code(text[:2000] + "\n\n... (truncated)")
            else:
                st.code(text)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)

            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Extracted skills & tools</div>', unsafe_allow_html=True)
            if skills:
                skill_html = "".join([f'<span class="badge">{s}</span>' for s in skills])
                st.markdown(skill_html, unsafe_allow_html=True)
            else:
                st.markdown('<div class="muted">No known skills detected</div>', unsafe_allow_html=True)

            if tools:
                tool_html = "".join([f'<span class="badge tool-badge">{t}</span>' for t in tools])
                st.markdown('<div style="margin-top:8px">' + tool_html + '</div>', unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Role recommendation</div>', unsafe_allow_html=True)
            ranked, scores = recommend_role(skills)
            for role, sc in ranked[:3]:
                st.write(f"**{role}** — {sc*100:.0f}% match")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Missing skills to improve for AI/ML internship</div>', unsafe_allow_html=True)
            missing = suggest_missing_skills_ai_ml(skills)
            if missing:
                miss_html = "".join([f'<div class="muted">• {m}</div>' for m in missing])
                st.markdown(miss_html, unsafe_allow_html=True)
            else:
                st.markdown('<div class="muted">You have most core AI/ML skills listed.</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">Resume score & suggestions</div>', unsafe_allow_html=True)
            score = score_resume(skills, explicit_roles, text)
            st.progress(int(score))
            st.markdown(f'<div style="display:flex;align-items:center;gap:12px"><div class="big-score">{int(score)}/100</div><div class="muted">(higher is better)</div></div>', unsafe_allow_html=True)

            suggestions = []
            if score < 60:
                suggestions.append("Add clear AI/ML projects with results and metrics.")
            if "python" not in [s.lower() for s in skills]:
                suggestions.append("Make Python skills and relevant libraries prominent.")
            if "git" not in [s.lower() for s in skills]:
                suggestions.append("Add version control experience (Git).")

            if suggestions:
                for s in suggestions:
                    st.markdown(f'<div class="muted">• {s}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="muted">Resume looks good for applying to internships — emphasize projects and measurable impact.</div>', unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.markdown('<div style="padding:8px 4px"><strong>Navigation</strong></div>', unsafe_allow_html=True)
page = st.sidebar.radio("Go to", ["Home", "Analyze Resume", "Samples", "About"])

if page == "Home":
    render_home()
elif page == "Analyze Resume":
    render_analyze()
elif page == "Samples":
    render_samples()
elif page == "About":
    render_about()


with st.container():
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown('<div class="app-header">', unsafe_allow_html=True)
        st.markdown('<div><h1 class="app-title">🚀 Smart Resume Analyzer</h1><div class="app-sub">Upload a PDF resume to extract skills, tools, role recommendations and a resume score.</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Quick Tips</div>', unsafe_allow_html=True)
        st.markdown('<ul class="muted"><li>Use a clear PDF resume</li><li>Highlight projects and metrics</li><li>Include technologies and tools</li></ul>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown('---')

with st.container():
    left, right = st.columns([2, 3])

    with left:
        st.markdown('<div class="card upload-box">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
        st.markdown('<div class="muted">Supported: PDF. Max size: 5MB</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Summary / download actions
        st.markdown('<div class="card" style="margin-top:12px">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Actions</div>', unsafe_allow_html=True)
        st.button('Download suggestions as TXT')
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        # placeholder for results
        results_container = st.empty()

if uploaded_file is not None:
    with st.spinner("Extracting text..."):
        text = extract_text_from_pdf(uploaded_file)

    skills, tools, explicit_roles = extract_skills_tools_roles(text)

    # Render results into the right column container
    with results_container.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Resume preview</div>', unsafe_allow_html=True)
        if len(text) > 2000:
            st.code(text[:2000] + "\n\n... (truncated)")
        else:
            st.code(text)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)

        # Skills and tools
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Extracted skills & tools</div>', unsafe_allow_html=True)
        if skills:
            skill_html = "".join([f'<span class="badge">{s}</span>' for s in skills])
            st.markdown(skill_html, unsafe_allow_html=True)
        else:
            st.markdown('<div class="muted">No known skills detected</div>', unsafe_allow_html=True)

        if tools:
            tool_html = "".join([f'<span class="badge tool-badge">{t}</span>' for t in tools])
            st.markdown('<div style="margin-top:8px">' + tool_html + '</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Role recommendations
        st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Role recommendation</div>', unsafe_allow_html=True)
        ranked, scores = recommend_role(skills)
        for role, sc in ranked[:3]:
            st.write(f"**{role}** — {sc*100:.0f}% match")
        st.markdown('</div>', unsafe_allow_html=True)

        # Missing skills for AI/ML
        st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Missing skills to improve for AI/ML internship</div>', unsafe_allow_html=True)
        missing = suggest_missing_skills_ai_ml(skills)
        if missing:
            miss_html = "".join([f'<div class="muted">• {m}</div>' for m in missing])
            st.markdown(miss_html, unsafe_allow_html=True)
        else:
            st.markdown('<div class="muted">You have most core AI/ML skills listed.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Resume score and suggestions
        st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Resume score & suggestions</div>', unsafe_allow_html=True)
        score = score_resume(skills, explicit_roles, text)
        st.progress(int(score))
        st.markdown(f'<div style="display:flex;align-items:center;gap:12px"><div class="big-score">{int(score)}/100</div><div class="muted">(higher is better)</div></div>', unsafe_allow_html=True)

        suggestions = []
        if score < 60:
            suggestions.append("Add clear AI/ML projects with results and metrics.")
        if "python" not in [s.lower() for s in skills]:
            suggestions.append("Make Python skills and relevant libraries prominent.")
        if "git" not in [s.lower() for s in skills]:
            suggestions.append("Add version control experience (Git).")

        if suggestions:
            for s in suggestions:
                st.markdown(f'<div class="muted">• {s}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="muted">Resume looks good for applying to internships — emphasize projects and measurable impact.</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('---')
        st.caption('Prompt used: "Extract skills, tools, and job roles from this resume text. Also suggest missing skills to improve for AI/ML internship."')
