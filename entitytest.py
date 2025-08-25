import os
import gradio as gr
import requests
from pprint import pformat

# Configure your ngrok URL here (or localhost if testing locally)
MILVUS_API_URL = "https://6dd5e6c6030b.ngrok-free.app/resume/similarity"  # Replace with ngrok URL if needed

class CareerAdvisor:
    def __init__(self):
        self.demo = gr.Blocks(title="AI Career Advisor", theme=gr.themes.Soft())

        with self.demo:
            gr.Markdown("<h1 style='text-align: center'>📄 AI Career Advisor</h1>"
                        "<p style='text-align: center'>Upload your resume for personalized career guidance</p>")

            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 1. Upload Your Resume")
                    self.resume_file = gr.File(label="PDF Only", file_types=[".pdf"])
                    self.column_count = gr.Radio([1, 2], label="Resume Layout", info="Number of columns in your resume", value=1)
                    self.submit_btn = gr.Button("Analyze My Resume", variant="primary")

                with gr.Column(scale=2):
                    self.status_output = gr.Textbox(label="Status", interactive=False)
                    self.final_llm_output = gr.Markdown(label="Career Recommendations")

                    with gr.Accordion("Technical Details (Optional)", open=False):
                        with gr.Tabs():
                            with gr.TabItem("Extracted Resume Data"):
                                self.entities_output = gr.JSON(label="Parsed Entities")
                            with gr.TabItem("Role Similarity Results"):
                                self.matches_output = gr.JSON(label="Top Matches")

            self.submit_btn.click(
                fn=self.run_resume_pipeline,
                inputs=[self.resume_file, self.column_count],
                outputs=[self.status_output, self.entities_output, self.matches_output, self.final_llm_output]
            )

    def run_resume_pipeline(self, resume_file, column_count):
        if not resume_file:
            return "❌ Please upload a resume PDF.", None, None, None

        if column_count not in [1, 2]:
            return "❌ Invalid column count. Please choose 1 or 2.", None, None, None

        try:
            # Simulate resume parsing and entity extraction
            entities = {
                "skills": ["Python", "Machine Learning", "Data Analysis"],
                "roles": ["Data Scientist", "ML Engineer"],
                "organizations": ["Google", "Microsoft"],
                "education": ["MS in Computer Science"]
            }

            print("\n📦 Extracted Entities:\n", pformat(entities))

            # Call local Milvus search API
            try:
                response = requests.post(
                    MILVUS_API_URL,
                    json=entities,
                    timeout=20
                )
                response.raise_for_status()
                similarity_results = response.json()

                print("\n📦 Similarity Results from Milvus:\n")
                for collection, matches in similarity_results.items():
                    print(f"\n🔸 Collection: {collection}")
                    if isinstance(matches, str):
                        print(f" - Error: {matches}")
                        continue
                    for match in matches:
                        data = match["data"]
                        print(f" - ID: {match['id']}, Score: {match['score']:.4f}")
                        for field, value in data.items():
                            print(f"   • {field}: {value}")

            except Exception as e:
                print(f"\n❌ Failed to fetch similarity results: {e}")
                return f"❌ Failed to fetch similarity results: {e}", entities, None, None

            # Generate LLM prompt with both entities and similarity results
            prompt = self._generate_llm_prompt(entities, similarity_results)
            print("\n📝 LLM Prompt:\n", prompt)

            # Simulate LLM response (replace with your actual LLM call)
            llm_response = self._simulate_llm_response(prompt)

            return "✅ Analysis complete! See recommendations below.", entities, similarity_results, llm_response

        except Exception as e:
            return f"❌ Error in pipeline: {str(e)}", None, None, None

    def _generate_llm_prompt(self, entities, similarity_results):
        return f"""
        Analyze this resume data and provide career recommendations:

        === RESUME ENTITIES ===
        {pformat(entities)}

        === SIMILAR ROLES FOUND ===
        {pformat(similarity_results)}

        Provide detailed analysis with these sections:
        1. Missing skills compared to similar roles
        2. Upskilling plan tailored to career goals
        3. 3-5 year career path projection
        4. Readiness score (0-100) with justification
        5. Alternative career paths with explanations

        Format with clear markdown headers and bullet points.
        """

    def _simulate_llm_response(self, prompt):
        return f"""
        ## Career Recommendations

        ### Missing Skills:
        - Advanced Deep Learning frameworks (PyTorch Lightning, TensorFlow)
        - Cloud deployment (AWS SageMaker, GCP Vertex AI)
        - MLOps tools (MLflow, Kubeflow)

        ### Upskilling Plan:
        1. **Months 1-3**: Advanced ML specialization course
        2. **Months 4-6**: Cloud certification (AWS ML Specialty)
        3. **Months 7-12**: Build portfolio with 3 real-world projects

        ### 3-5 Year Career Path:
        - **Year 1**: Senior Data Scientist (IC4 level)
        - **Year 3**: ML Tech Lead or Manager
        - **Year 5**: Director of Data Science or AI Architect

        ### Readiness Score: 82/100
        - Strengths: Strong fundamentals, good experience
        - Areas for improvement: Production deployment experience

        ### Alternative Roles:
        1. **ML Engineer**: Better fit if you enjoy implementation
        2. **Data Engineer**: If you prefer data pipelines
        3. **AI Product Manager**: If you enjoy business aspects
        """

    def run(self):
        self.demo.launch(share=True)


if __name__ == "__main__":
    app = CareerAdvisor()
    app.run()
