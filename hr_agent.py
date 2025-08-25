# agents/hr_agent.py

from typing import Dict, Any
import sys
import os

# Set path to import local modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.team_builder import generate_team_structure
from services.resume_parser import parse_resume
from services.role_benchmark import match_candidate_to_roles

def get_team_structure(project_description: str) -> Dict[str, Any]:
    """
    Uses LLM to generate an ideal team structure from a given project description.
    """
    print("🚀 Generating team structure from project description...")
    try:
        structure = generate_team_structure(project_description)
        
        if "error" in structure:
            print(f"❌ LLM Error: {structure['error']}")
        else:
            print("✅ Team structure generated")
        
        return structure
    except Exception as e:
        print(f"🔥 Exception during team generation: {str(e)}")
        return {
            "error": str(e),
            "status": "failed"
        }

def benchmark_resume_against_team(team_structure: Dict[str, Any], resume_path: str) -> Dict[str, Any]:
    """
    Parse the resume and evaluate the candidate fit for each role in the team structure.
    """
    print(f"📄 Parsing resume from: {resume_path}")
    
    try:
        resume_data = parse_resume(resume_path, columns=1)
        resume_text = resume_data.get("text", "")
        
        if not resume_text:
            raise ValueError("No resume text extracted")

        print(f"✅ Resume parsed ({len(resume_text)} characters)")

        print("🎯 Matching candidate to roles in team...")
        evaluation = match_candidate_to_roles(team_structure, resume_text)

        return {
            "resume_preview": resume_text[:500] + "..." if len(resume_text) > 500 else resume_text,
            "evaluation": evaluation,
            "status": "success"
        }

    except Exception as e:
        return {
            "error": str(e),
            "status": "failed",
            "exception": type(e).__name__
        }
