from langgraph.graph import StateGraph, END
from typing import TypedDict
from agents import analyze_fit, improve_resume, generate_cover_letter
from database import init_db, save_application
from datetime import datetime

# State definition
class AgentState(TypedDict):
    resume: str
    jd: str
    match_score: int
    skill_gaps: str
    matched_skills: str
    job_title: str
    company: str
    resume_suggestions: str
    cover_letter: str

# Node 1 — Analyze fit
def analyze_node(state: AgentState) -> AgentState:
    print("🔍 Analyzing JD vs Resume...")
    result = analyze_fit(state["resume"], state["jd"])
    return {
        **state,
        "match_score": result.get("match_score", 0),
        "skill_gaps": result.get("skill_gaps", ""),
        "matched_skills": result.get("matched_skills", ""),
        "job_title": result.get("job_title", "Unknown"),
        "company": result.get("company", "Not mentioned")
    }

# Node 2 — Resume suggestions
def resume_node(state: AgentState) -> AgentState:
    print("📝 Generating resume suggestions...")
    suggestions = improve_resume(state["resume"], state["jd"], state["skill_gaps"])
    return {**state, "resume_suggestions": suggestions}

# Node 3 — Cover letter
def cover_letter_node(state: AgentState) -> AgentState:
    print("✉️ Writing cover letter...")
    letter = generate_cover_letter(
        state["resume"], state["jd"],
        state["job_title"], state["company"]
    )
    return {**state, "cover_letter": letter}

# Node 4 — Save to DB
def save_node(state: AgentState) -> AgentState:
    print("💾 Saving to database...")
    save_application({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "job_title": state["job_title"],
        "company": state["company"],
        "match_score": state["match_score"],
        "skill_gaps": state["skill_gaps"],
        "resume_suggestions": state.get("resume_suggestions", "N/A"),
        "cover_letter": state["cover_letter"]
    })
    return state

# Routing logic
def should_improve_resume(state: AgentState) -> str:
    if state["match_score"] < 70:
        return "improve_resume"
    return "cover_letter"

# Build graph
def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("analyze", analyze_node)
    graph.add_node("improve_resume", resume_node)
    graph.add_node("cover_letter", cover_letter_node)
    graph.add_node("save", save_node)

    graph.set_entry_point("analyze")

    graph.add_conditional_edges("analyze", should_improve_resume, {
        "improve_resume": "improve_resume",
        "cover_letter": "cover_letter"
    })

    graph.add_edge("improve_resume", "cover_letter")
    graph.add_edge("cover_letter", "save")
    graph.add_edge("save", END)

    return graph.compile()

# Test run
if __name__ == "__main__":
    init_db()
    app = build_graph()

    sample_resume = """
    Data Scientist with experience in RAG, LangChain, FastAPI, Azure.
    Built production chatbot reducing manual effort by 80%.
    """

    sample_jd = """
    Company: TechCorp
    Role: AI Engineer
    We need someone with LangChain, LangGraph, Python, AWS experience.
    Must have experience with Agentic AI and LLM deployment.
    """

    result = app.invoke({
        "resume": sample_resume,
        "jd": sample_jd,
        "match_score": 0,
        "skill_gaps": "",
        "matched_skills": "",
        "job_title": "",
        "company": "",
        "resume_suggestions": "",
        "cover_letter": ""
    })

    print("\n✅ DONE!")
    print(f"Match Score: {result['match_score']}%")
    print(f"Skill Gaps: {result['skill_gaps']}")
    print(f"\nCover Letter:\n{result['cover_letter']}")