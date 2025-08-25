import os
import sys
import gradio as gr
import requests

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))
from services.resume_parser import parse_resume
from services.llm_entity_extractor import extract_entities_from_parsed_resume
from services.llm_service import query_llm
from services.course_recommender import extract_missing_skills, build_recommendations


SIMILARITY_API_URL = "https://6dd5e6c6030b.ngrok-free.app/resume/similarity"

global_llm_output = ""

def run_resume_pipeline(resume_file, column_count):
    global global_llm_output

    if not resume_file:
        return "❌ Please upload a resume PDF.", None, None, None

    if column_count not in [1, 2]:
        return "❌ Invalid column count. Please choose 1 or 2.", None, None, None

    try:
        resume_path = resume_file.name
        parsed_text = parse_resume(resume_path, column_count)
        entities = extract_entities_from_parsed_resume(parsed_text)

        if not entities or not isinstance(entities, dict):
            return "❌ Entity extraction failed.", None, None, None

        response = requests.post(SIMILARITY_API_URL, json=entities, timeout=20)
        response.raise_for_status()
        similarity_results = response.json()

        prompt = f"""
        Analyze the following candidate data and recommend a career path.

        Resume Data:
        {entities}

        Similar Role Matches:
        {similarity_results}

        Provide:
        1. Missing skills
        2. Upskilling plan
        3. 3-5 year career path
        4. Readiness score (0-100)
        5. Alternative career roles

        Format your response with clear section headers.
        """

        llm_response = query_llm(prompt=prompt, model_type="instruct", max_tokens=1024)
        cleaned_output = llm_response.split('---')[-1].strip() if '---' in llm_response else llm_response

        global_llm_output = cleaned_output

        return "✅ Analysis complete!", entities, similarity_results, cleaned_output

    except Exception as e:
        return f"❌ Error in pipeline: {str(e)}", None, None, None

def get_course_recommendations():
    global global_llm_output
    if not global_llm_output:
        return "❌ Run resume analysis first.", None, None

    skill_gaps = extract_missing_skills(global_llm_output)
    recommendations = build_recommendations(skill_gaps)

    return "✅ Course recommendations generated.", skill_gaps, recommendations["course_recommendations"]

# ==== Gradio UI ====

with gr.Blocks(title="AI Career Advisor", theme=gr.themes.Soft()) as demo:
    gr.Markdown("<h1 style='text-align: center'>📄 AI Career Advisor</h1>")

    with gr.Row():
        with gr.Column(scale=1):
            resume_file = gr.File(label="Upload Resume (PDF)", file_types=[".pdf"])
            column_count = gr.Radio([1, 2], label="Resume Layout")
            submit_btn = gr.Button("🔍 Analyze My Resume")

        with gr.Column(scale=2):
            status_output = gr.Textbox(label="Status", interactive=False)
            final_llm_output = gr.Markdown(label="📈 Career Recommendations")

            with gr.Accordion("🔧 Technical Details", open=False):
                with gr.Tabs():
                    with gr.TabItem("Parsed Entities"):
                        entities_output = gr.JSON(label="Entities")
                    with gr.TabItem("Similarity Results"):
                        matches_output = gr.JSON(label="Top Role Matches")

    submit_btn.click(
        fn=run_resume_pipeline,
        inputs=[resume_file, column_count],
        outputs=[status_output, entities_output, matches_output, final_llm_output]
    )

    gr.Markdown("---")
    gr.Markdown("## 🎓 Course Mapper")

    course_btn = gr.Button("📚 Get Course Recommendations")
    course_status = gr.Textbox(label="Course Status", interactive=False)
    skill_output = gr.JSON(label="🧠 Extracted Skills")
    course_output = gr.JSON(label="🎓 Recommended Courses")

    course_btn.click(
        fn=get_course_recommendations,
        outputs=[course_status, skill_output, course_output]
    )

if __name__ == "__main__":
    demo.launch(share=True)
from services.course_recommender import extract_missing_skills, build_recommendations

SIMILARITY_API_URL = "https://6dd5e6c6030b.ngrok-free.app/resume/similarity"
global_llm_output = ""

def run_resume_pipeline(resume_file, column_count):
    global global_llm_output

    if not resume_file:
        return "❌ Please upload a resume PDF.", None, None, None

    if column_count not in [1, 2]:
        return "❌ Invalid column count. Please choose 1 or 2.", None, None, None

    try:
        resume_path = resume_file.name
        parsed_text = parse_resume(resume_path, column_count)
        entities = extract_entities_from_parsed_resume(parsed_text)

        if not entities or not isinstance(entities, dict):
            return "❌ Entity extraction failed.", None, None, None

        response = requests.post(SIMILARITY_API_URL, json=entities, timeout=20)
        response.raise_for_status()
        similarity_results = response.json()

        prompt = f"""
        Analyze the following candidate data and recommend a career path.

        Resume Data:
        {entities}

        Similar Role Matches:
        {similarity_results}

        Provide:
        1. Missing skills
        2. Upskilling plan
        3. 3-5 year career path
        4. Readiness score (0-100)
        5. Alternative career roles
        6. Recommended skills

        Format your response with clear section headers.
        """

        llm_response = query_llm(prompt=prompt, model_type="instruct", max_tokens=1024)
        cleaned_output = llm_response.split('---')[-1].strip() if '---' in llm_response else llm_response
        global_llm_output = cleaned_output

        return "✅ Analysis complete!", entities, similarity_results, cleaned_output

    except Exception as e:
        return f"❌ Error in pipeline: {str(e)}", None, None, None

def get_course_recommendations():
    global global_llm_output
    if not global_llm_output:
        return "❌ Run resume analysis first.", None, None

    skill_gaps = extract_missing_skills(global_llm_output)
    if not skill_gaps:
        return "⚠️ No skills found in LLM output.", [], []

    recommendations = build_recommendations(skill_gaps)
    return "✅ Course recommendations generated.", skill_gaps, recommendations["course_recommendations"]

# ==== Gradio UI ====

with gr.Blocks(title="AI Career Advisor", theme=gr.themes.Soft()) as demo:
    gr.Markdown("<h1 style='text-align: center'>📄 AI Career Advisor</h1>")

    with gr.Row():
        with gr.Column(scale=1):
            resume_file = gr.File(label="Upload Resume (PDF)", file_types=[".pdf"])
            column_count = gr.Radio([1, 2], label="Resume Layout")
            submit_btn = gr.Button("🔍 Analyze My Resume")

        with gr.Column(scale=2):
            status_output = gr.Textbox(label="Status", interactive=False)
            final_llm_output = gr.Markdown(label="📈 Career Recommendations")

            with gr.Accordion("🔧 Technical Details", open=False):
                with gr.Tabs():
                    with gr.TabItem("Parsed Entities"):
                        entities_output = gr.JSON(label="Entities")
                    with gr.TabItem("Similarity Results"):
                        matches_output = gr.JSON(label="Top Role Matches")

    submit_btn.click(
        fn=run_resume_pipeline,
        inputs=[resume_file, column_count],
        outputs=[status_output, entities_output, matches_output, final_llm_output]
    )

    gr.Markdown("---")
    gr.Markdown("## 🎓 Course Mapper")

    course_btn = gr.Button("📚 Get Course Recommendations")
    course_status = gr.Textbox(label="Course Status", interactive=False)
    skill_output = gr.JSON(label="🧠 Extracted Skills")
    course_output = gr.JSON(label="🎓 Recommended Courses")

    course_btn.click(
        fn=get_course_recommendations,
        outputs=[course_status, skill_output, course_output]
    )

if __name__ == "__main__":
    demo.launch(share=True)
