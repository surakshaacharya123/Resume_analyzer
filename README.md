# Smart Resume Analyzer (Streamlit)

Simple Streamlit app that analyzes uploaded PDF resumes and extracts skills, tools, recommends roles, suggests missing AI/ML skills, and computes a basic resume score.

Files:
- `app.py` - Streamlit app
- `utils.py` - helpers (PDF extraction, skill matching, scoring)
- `skills_data.py` - skill lists and role mappings
- `requirements.txt` - dependencies

How to run (Windows PowerShell):

```powershell
# 1. Create and activate virtual environment (optional but recommended)
python -m venv .venv; .\.venv\Scripts\Activate.ps1
# 2. Install dependencies
pip install -r requirements.txt
# 3. Run Streamlit
streamlit run app.py
```

Notes:
- This is a rule-based analyzer, suitable as a lightweight demo. You can plug an LLM (OpenAI, etc.) to generate richer suggestions if you have an API key.
