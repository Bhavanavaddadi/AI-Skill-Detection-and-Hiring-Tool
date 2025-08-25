from typing import Dict, List
import requests
import numpy as np
from config.milvus_config import MILVUS_CONFIG
from services.embedding_service import EmbeddingService


class CareerMapperAgent:
    def __init__(self):
        self.proxy_url = "https://3feb9476f609.ngrok-free.app/search"  # Your FastAPI endpoint
        self.embedder = EmbeddingService()
        self.default_collection = "role_skills"
        self.search_params = {
            "metric_type": "COSINE",  # Must match your collection index
            "params": {"ef": 200}     # HNSW search parameter
        }

    def analyze_skill_gap(self, user_skills: List[str], target_role: str) -> Dict:
        """Search through FastAPI proxy with optimized cosine similarity"""

        # 1. Generate and normalize embedding
        try:
            embedding = self.embedder.get_embedding(target_role)
            norm = np.linalg.norm(embedding)
            if norm == 0:
                raise ValueError("Zero vector embedding")
            embedding = (embedding / norm).tolist()
        except Exception as e:
            return {
                "status": "error",
                "message": f"Embedding failed: {str(e)}",
                "stage": "embedding"
            }

        # 2. Prepare proxy request payload
        payload = {
            "collection": self.default_collection,
            "vector": embedding,
            "top_k": 5,
            "agent_id": "career_mapper",
            "output_fields": ["role", "skill"],
            "search_params": self.search_params
        }

        # 3. Execute search through proxy
        try:
            response = requests.post(
                self.proxy_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            results = response.json()

            if not results.get("results"):
                return {
                    "status": "empty",
                    "message": "No matching skills found",
                    "query": target_role
                }

            formatted_results = [{
                "role": hit.get("role", ""),
                "skill": hit.get("skill", ""),
                "score": 1 - float(hit.get("distance", 0.0)),  # Convert L2 to cosine-like
                "id": hit.get("id", "")
            } for hit in results["results"]]

        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "message": f"Proxy search failed: {str(e)}",
                "error_details": getattr(e.response, "text", "") if hasattr(e, "response") else ""
            }

        # 4. Return standardized response
        return {
            "status": "success",
            "target_role": target_role,
            "user_skills": user_skills,
            "milvus_results": sorted(formatted_results, key=lambda x: x["score"], reverse=True),
            "debug_info": {
                "collection": self.default_collection,
                "vector_dim": len(embedding),
                "proxy_used": True,
                "search_params": self.search_params
            }
        }
