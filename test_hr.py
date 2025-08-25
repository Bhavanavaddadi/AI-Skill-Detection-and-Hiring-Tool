# app/hr_match_flow.py
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.team_builder import generate_team_structure
from services.resume_parser import parse_resume
from services.role_benchmark import match_candidate_to_roles

project_description = "We are building a web-based AI platform for resume parsing and job recommendations. It involves fullstack dev, ML, LLMs, and DevOps."

# 1. Generate team structure
structure = generate_team_structure(project_description)

# 2. Parse the uploaded resume
resume_data = parse_resume("resumes/resumetext.pdf", columns=2)

# 3. Match candidate to roles
match_result = match_candidate_to_roles(structure, resume_data["text"])

print(match_result)
