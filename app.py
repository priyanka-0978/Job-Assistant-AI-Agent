import streamlit as st
from main import build_graph
from database import init_db, get_all_applications
from datetime import datetime

init_db()
app = build_graph()

st.set_page_config(page_title="AI Job Assistant", page_icon="🤖", layout="wide")
st.title("🤖 AI Job Application Assistant")

tab1, tab2 = st.tabs(["📋 Analyze Application", "📊 Dashboard"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Your Resume")
        resume = st.text_area("Paste your resume here", height=300)
    
    with col2:
        st.subheader("💼 Job Description")
        jd = st.text_area("Paste the JD here", height=300)
    
    if st.button("🚀 Analyze & Generate", type="primary"):
        if not resume or not jd:
            st.error("Resume aur JD dono daalo!")
        else:
            with st.spinner("AI agents kaam kar rahe hain..."):
                result = app.invoke({
                    "resume": resume,
                    "jd": jd,
                    "match_score": 0,
                    "skill_gaps": "",
                    "matched_skills": "",
                    "job_title": "",
                    "company": "",
                    "resume_suggestions": "",
                    "cover_letter": ""
                })
            
            score = result["match_score"]
            
            st.divider()
            
            col3, col4, col5 = st.columns(3)
            with col3:
                color = "🟢" if score >= 70 else "🔴"
                st.metric(f"{color} Match Score", f"{score}%")
            with col4:
                st.metric("🏢 Company", result["company"])
            with col5:
                st.metric("💼 Role", result["job_title"])
            
            st.divider()
            
            if result.get("skill_gaps"):
                st.subheader("❌ Skill Gaps")
                gaps = result["skill_gaps"].split(",")
                cols = st.columns(len(gaps))
                for i, gap in enumerate(gaps):
                    cols[i].error(gap.strip())
            
            if result.get("matched_skills"):
                st.subheader("✅ Matched Skills")
                skills = result["matched_skills"].split(",")
                cols = st.columns(len(skills))
                for i, skill in enumerate(skills):
                    cols[i].success(skill.strip())
            
            if score < 70 and result.get("resume_suggestions"):
                st.subheader("📝 Resume Improvement Suggestions")
                st.info(result["resume_suggestions"])
            
            st.subheader("✉️ Generated Cover Letter")
            st.text_area("Cover Letter", result["cover_letter"], height=300)
            st.download_button(
                "⬇️ Download Cover Letter",
                result["cover_letter"],
                file_name="cover_letter.txt"
            )

with tab2:
    st.subheader("📊 Application History")
    rows = get_all_applications()
    
    if not rows:
        st.info("Abhi koi application save nahi hui!")
    else:
        for row in rows:
            with st.expander(f"🏢 {row[2]} — {row[3]} | Score: {row[4]}% | {row[1]}"):
                st.write(f"**Skill Gaps:** {row[5]}")
                if row[6] and row[6] != "N/A":
                    st.write(f"**Resume Suggestions:** {row[6]}")
                st.write(f"**Cover Letter:**")
                st.text(row[7])