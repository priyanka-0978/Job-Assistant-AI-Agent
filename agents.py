from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile"
)

# Agent 1 — Match Score + Skill Gap
def analyze_fit(resume: str, jd: str) -> dict:
    prompt = ChatPromptTemplate.from_template("""
You are an expert recruiter and career coach.

Given this resume and job description, analyze the fit.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

Respond in this EXACT format:
MATCH_SCORE: (number 0-100)
SKILL_GAPS: (comma separated list of missing skills)
MATCHED_SKILLS: (comma separated list of matching skills)
JOB_TITLE: (extract job title from JD)
COMPANY: (extract company name from JD, if not found write "Not mentioned")
""")
    chain = prompt | llm
    response = chain.invoke({"resume": resume, "jd": jd})
    
    lines = response.content.strip().split("\n")
    result = {}
    for line in lines:
        if "MATCH_SCORE:" in line:
            result["match_score"] = int(''.join(filter(str.isdigit, line)))
        elif "SKILL_GAPS:" in line:
            result["skill_gaps"] = line.split(":", 1)[1].strip()
        elif "MATCHED_SKILLS:" in line:
            result["matched_skills"] = line.split(":", 1)[1].strip()
        elif "JOB_TITLE:" in line:
            result["job_title"] = line.split(":", 1)[1].strip()
        elif "COMPANY:" in line:
            result["company"] = line.split(":", 1)[1].strip()
    
    return result

# Agent 2 — Resume Suggestions (only if score < 70)
def improve_resume(resume: str, jd: str, skill_gaps: str) -> str:
    prompt = ChatPromptTemplate.from_template("""
You are an expert resume coach.

Based on these skill gaps, suggest specific bullet points to add to the resume.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

SKILL GAPS:
{skill_gaps}

Give 3-5 specific, actionable resume bullet points the candidate should add or improve.
Keep them achievement-oriented with metrics where possible.
""")
    chain = prompt | llm
    response = chain.invoke({"resume": resume, "jd": jd, "skill_gaps": skill_gaps})
    return response.content.strip()

# Agent 3 — Cover Letter Generator
def generate_cover_letter(resume: str, jd: str, job_title: str, company: str) -> str:
    prompt = ChatPromptTemplate.from_template("""
You are an expert cover letter writer.

Write a compelling, personalized cover letter for this candidate.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

JOB TITLE: {job_title}
COMPANY: {company}

Write a professional 3-paragraph cover letter:
1. Strong opening with specific role interest
2. Key achievements from resume matching the JD
3. Confident closing

Keep it under 250 words. Do not use generic phrases.
""")
    chain = prompt | llm
    response = chain.invoke({
        "resume": resume,
        "jd": jd,
        "job_title": job_title,
        "company": company
    })
    return response.content.strip()