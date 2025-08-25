# tests/hr_grad.py

import os
import sys
import json

# Add project root to import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.hr_agent import get_team_structure, benchmark_resume_against_team

SAMPLE_RESUME_PATH = "resumes/resumetext.pdf"

def test_team_structure():
    print("\n--- 🔧 TEST: Team Structure Generation ---")
    project_description = (
        "We are building a cloud-native, scalable AI platform for analyzing healthcare data. "
        "The platform must support real-time data pipelines, secure user access, and model deployment."
    )
    
    try:
        structure = get_team_structure(project_description)
        print("📐 Generated Team Structure:")
        print(json.dumps(structure, indent=2))
    except Exception as e:
        print(f"❌ Failed to generate structure: {e}")

def test_benchmark_resume():
    print("\n--- 🔬 TEST: Resume Benchmarking ---")
    project_description = (
        "We are building a cloud-native, scalable AI platform for analyzing healthcare data. "
        "The platform must support real-time data pipelines, secure user access, and model deployment."
    )
    
    try:
        structure = get_team_structure(project_description)
    except Exception as e:
        print(f"❌ Structure generation failed, skipping benchmarking. Error: {e}")
        return
    
    if not os.path.exists(SAMPLE_RESUME_PATH):
        print(f"❌ Sample resume not found at: {SAMPLE_RESUME_PATH}")
        return
    
    try:
        result = benchmark_resume_against_team(structure, SAMPLE_RESUME_PATH)
        print("📊 Benchmark Result:")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"❌ Failed to benchmark resume: {e}")

if __name__ == "__main__":
    test_team_structure()
    # test_benchmark_resume()  # Uncomment if you want to test with resume
