import re
import streamlit as st
from pypdf import PdfReader
from groq import Groq

SKILLS = [
    "python", "java", "c", "c++", "javascript", "html", "css", "react",
    "fastapi", "rest apis", "sql", "mysql", "postgresql", "git", "github",
    "data structures", "algorithms", "oop", "dbms", "testing", "debugging",
    "problem-solving", "teamwork", "communication",
]

def extract_text(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text

def find_skills(text):
    text = " ".join(text.lower().split())  # tidy up spaces and line breaks
    found = set()
    for skill in SKILLS:
        pattern = r"(?<![\w+#])" + re.escape(skill) + r"(?![\w+#])"
        if re.search(pattern, text):
            found.add(skill)
    return found
def get_ai_feedback(resume_text, job_description):
    # hide email and phone number before sending
    resume_text = re.sub(r"\S+@\S+", "[email]", resume_text)
    resume_text = re.sub(r"\+?\d[\d\s-]{8,}\d", "[phone]", resume_text)

    prompt = f"""You are a resume reviewer for internship applications.
Compare the resume with the job description and give:
1. Strengths (3 points)
2. Gaps (3 points)
3. Specific improvements (3 points)
Do not invent skills or experience that are not in the resume.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}"""

    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content
st.title("Resume Analyzer")

resume = st.file_uploader("Upload your resume", type="pdf")
job_description = st.text_area("Paste the job description", height=200)

if st.button("Analyze"):
    if resume is None:
        st.warning("Please upload your resume.")
    elif not job_description.strip():
        st.warning("Please paste a job description.")
    else:
        resume_skills = find_skills(extract_text(resume))
        job_skills = find_skills(job_description)

        if not job_skills:
            st.info("No known skills found in the job description.")
        else:
            matched = job_skills & resume_skills
            missing = job_skills - resume_skills
            score = round(len(matched) / len(job_skills) * 100)

            st.metric("Match score", f"{score}%")
            st.write("**Matched:**", ", ".join(sorted(matched)) or "None")
            st.write("**Missing:**", ", ".join(sorted(missing)) or "None")
        st.subheader("AI feedback")
        try:
            with st.spinner("Analyzing..."):
                st.markdown(get_ai_feedback(extract_text(resume), job_description))
        except Exception as e:
            st.error(f"AI feedback failed: {e}")