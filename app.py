# app.py
# -----------------------------
# "Ask Almas" — a tiny self-serve Q&A bot you can share on LinkedIn
# Runs on Streamlit. Answers from your own profile bullets and FAQs.
# Optionally uses OpenAI (if OPENAI_API_KEY is set in Streamlit Secrets).
# -----------------------------

import os
from datetime import datetime
from typing import List, Dict

import streamlit as st

# -----------------------------
# 1) Edit your profile here
# -----------------------------
PROFILE: Dict[str, str] = {
    "name": "Almas Fathimah",
    "title": "Data/AI Engineer • SQL • Power BI • Python • Databricks",
    "location": "Towson, MD (Open to Relocation)",
    "email": "almasfathima4@gmail.com",
    "phone": "+1-667-334-1464",
    "linkedin": "https://www.linkedin.com/in/almas-fathimah-90/",
    "github": "https://github.com/AlmasFathimah124",
}

# Keep each bullet ≤ ~300–400 chars; factual and concise.
RESUME_SNIPPETS: List[str] = [
    "5+ years in Data/AI; strong in SQL, Python, Power BI, Databricks, PySpark.",
    "Built ETL/ELT pipelines and real‑time dashboards; improved reporting speed by 30–45%.",
    "Experience across finance ops analytics, IoT/telematics, and healthcare projects.",
    "Deployed analytics in cloud: Azure, AWS (Glue, Lambda, S3), Snowflake.",
    "Early career in QA/embedded; used SQL for KPI reporting and test data analysis.",
]

FAQ: Dict[str, str] = {
    "What roles are you targeting?": "Data Analyst, Analytics Engineer, Senior Data Scientist (applied), and AI/ML Engineer roles with a strong SQL/BI component.",
    "What tools do you use daily?": "SQL (SQL Server, Snowflake, Postgres), Python, Power BI, Databricks, PySpark; Git/GitHub; ADF/Airflow; Docker.",
    "Where are you based and can you relocate?": "Based in the U.S. (Towson, MD), open to remote, Baltimore/DC onsite, and relocation to UAE/Malaysia/India.",
    "When can you start?": "Immediate for most roles, depending on process timing.",
    "Work authorization?": "Please contact directly for current status and options.",
    "Top projects?": "IoT/telematics dashboards; finance ops KPIs (DSO, recovery); cost/usage analytics on Databricks + Power BI; clinical NLP classifier.",
}

# -----------------------------
# 2) Optional: LLM support (OpenAI)
# -----------------------------
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

client = None
if OPENAI_KEY:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_KEY)
    except Exception:
        client = None

def _local_answer(question: str) -> str:
    """Very simple retrieval: return relevant bullets/FAQs; fallback to default snippets."""
    q = (question or "").lower()
    hits = []
    # naive token matching
    toks = [t for t in q.replace("?", " ").split() if t]
    for b in RESUME_SNIPPETS:
        if any(tok in b.lower() for tok in toks):
            hits.append(f"• {b}")
    for k, v in FAQ.items():
        joined = f"{k} {v}".lower()
        if any(tok in joined for tok in toks):
            hits.append(f"• {k}: {v}")
    if not hits:
        hits = [f"• {b}" for b in RESUME_SNIPPETS[:4]]
    return "\n".join(hits[:6])

def _llm_answer(question: str) -> str:
    if not client:
        return _local_answer(question)
    # Build a compact system prompt
    context = "\n".join(f"- {s}" for s in RESUME_SNIPPETS)
    faq = "\n".join(f"Q: {k}\nA: {v}" for k, v in FAQ.items())
    system = f"""
You are 'Ask Almas', a concise assistant answering questions about the candidate below.
Only answer from the provided context. If unsure, say you can connect them with Almas.
Context bullets:
{context}

FAQs:
{faq}
    """.strip()
    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
            temperature=0.2,
            max_tokens=350,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return _local_answer(question)

# -----------------------------
# 3) UI
# -----------------------------
st.set_page_config(page_title="Ask Almas", page_icon="🗣️", layout="centered")

with st.sidebar:
    st.markdown("## 👋 About Almas")
    st.write(f"**{PROFILE['name']}**")
    st.write(PROFILE["title"])
    st.write(PROFILE["location"])
    st.markdown(f"[LinkedIn]({PROFILE['linkedin']}) · [GitHub]({PROFILE['github']})")
    st.write(PROFILE["email"])
    st.write(PROFILE["phone"])
    st.divider()
    st.caption("Tip: set OPENAI_API_KEY in Secrets for LLM answers (optional).")

st.markdown("# Ask Almas")
st.caption("A quick Q&A bot about my background, skills, and availability.")

q = st.text_input("Ask a question (e.g., 'What tools do you use daily?')", "What roles are you targeting?")

if st.button("Get answer", use_container_width=True) or q:
    with st.spinner("Thinking..."):
        ans = _llm_answer(q)
    st.markdown("### Answer")
    st.write(ans)

st.divider()
st.markdown("**Recruiters:** need more detail or a copy of my resume? Email or message me on LinkedIn.")
st.caption(f"Last updated: {datetime.utcnow().date().isoformat()} (UTC)")
