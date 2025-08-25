class CareerAdvisorLLMSimulator:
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
