import time
import sys
import os

# Add project root to path so imports work when run directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents import CareerMapperAgent  # Standard import now that LightningWork is removed


def test_agent_interaction():
    """Test the CareerMapperAgent with live Milvus through FastAPI proxy"""
    print("🚀 Starting CareerMapperAgent test...")

    # Initialize the agent
    agent = CareerMapperAgent()

    # Test case 1: Normal search
    print("\n🔍 Testing 'Data Scientist' role...")
    result = agent.analyze_skill_gap(
        user_skills=["Python", "SQL", "Machine Learning"],
        target_role="Data Scientist"
    )

    print(f"Status: {result['status']}")
    if result["status"] == "success":
        print("Top matching skills:")
        for idx, skill in enumerate(result["milvus_results"], 1):
            print(f"{idx}. {skill['skill']} (score: {skill['score']:.3f})")

    # Debug info
    if result.get("debug_info"):
        print("\n🔧 Debug Info:")
        for key, value in result["debug_info"].items():
            print(f"{key}: {value}")

    # Test case 2: Unknown role
    print("\n🔍 Testing unknown role 'Quantum Blockchain Engineer'...")
    unknown_result = agent.analyze_skill_gap(
        user_skills=["Python"],
        target_role="Quantum Blockchain Engineer"
    )
    print(f"Status: {unknown_result['status']}")
    print(f"Message: {unknown_result.get('message', '')}")


if __name__ == "__main__":
    start_time = time.time()
    test_agent_interaction()
    print(f"\n✅ Tests completed in {time.time() - start_time:.2f} seconds")
