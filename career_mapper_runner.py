from services.resume_parser import parse_resume
from agents.career_mapper import CareerMapperAgent

def run_mapper_on_resume(pdf_path: str, target_role: str, columns: int = 1):
    # Step 1: Parse Resume
    parsed_data = parse_resume(pdf_path, columns)
    user_skills = parsed_data.get("skills", [])
    
    if not user_skills:
        print("❌ No skills extracted.")
        return

    print("🔍 Extracted skills:", user_skills)

    # Step 2: Run Skill Gap Analysis
    mapper = CareerMapperAgent()
    result = mapper.analyze_skill_gap(user_skills, target_role)
    
    print("\n🎯 Career Mapping Result:")
    print(result)
    return result
