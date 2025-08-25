import gradio as gr
from services.resume_parser import parse_resume
from services.team_builder import generate_team_structure
from services.role_bench import benchmark_resume
from services.course_recommender import get_courses_from_llm_output

# Upload + parse resume
def handle_resume_upload(resume_file):
    parsed = parse_resume(resume_file.name)
    return parsed["text"]

# Step 1: Generate Team Structure
def generate_team(project_description):
    team_structure = generate_team_structure(project_description)
    return team_structure

# Step 2: Benchmark resume against team roles
def benchmark_candidate(project_description, resume_text):
    team_structure = generate_team_structure(project_description)
    final_llm_output = benchmark_resume(resume_text, team_structure)

    # 🧠 Add course recommendation step
    course_result = get_courses_from_llm_output(final_llm_output)

    return {
        "final_llm_output": final_llm_output,
        "extracted_skills": course_result["skills"],
        "recommended_courses": course_result["courses"],
    }

# Gradio Interface
with gr.Blocks() as demo:
    gr.Markdown("# 🧠 HR Team Matcher with Resume + Course Recommender")

    with gr.Row():
        project_description = gr.Textbox(label="📄 Project Description", placeholder="Describe your project...")
        resume_file = gr.File(label="📄 Upload Resume (PDF)")

    with gr.Row():
        btn_generate_team = gr.Button("1️⃣ Generate Team Structure")
        btn_benchmark = gr.Button("2️⃣ Benchmark Candidate + Recommend Courses")

    team_output = gr.Textbox(label="👥 Team Structure Output")
    resume_text_output = gr.Textbox(label="📄 Parsed Resume Text")
    llm_output_box = gr.Textbox(label="📊 Final Benchmarking Output")
    skills_box = gr.Textbox(label="🧠 Extracted Skills")
    course_box = gr.JSON(label="🎓 Recommended Courses")

    # Events
    btn_generate_team.click(fn=generate_team, inputs=[project_description], outputs=[team_output])
    resume_file.change(fn=handle_resume_upload, inputs=[resume_file], outputs=[resume_text_output])
    btn_benchmark.click(fn=benchmark_candidate, inputs=[project_description, resume_text_output],
                        outputs=[llm_output_box, skills_box, course_box])

demo.launch()
