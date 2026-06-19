from typing import List

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from config import settings

_ef = DefaultEmbeddingFunction()


def _get_collection():
    client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
    return client.get_or_create_collection(
        name=settings.chroma_collection,
        embedding_function=_ef,
        metadata={"hnsw:space": "cosine"},
    )


def find_similar_roles(skills: List[str], top_k: int = 5) -> List[dict]:
    query_text = ", ".join(skills) if skills else "general professional"
    collection = _get_collection()

    results = collection.query(
        query_texts=[query_text],
        n_results=min(top_k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )

    matches = []
    for i, (doc, meta, dist) in enumerate(zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    )):
        similarity = round(1 - dist, 4)
        matches.append({
            "role": meta.get("role", "Unknown"),
            "required_skills": meta.get("skills", "").split(","),
            "similarity_score": similarity,
            "rank": i + 1,
        })

    # Agentic refinement: if best score is low, broaden with individual skills
    if matches and matches[0]["similarity_score"] < 0.6 and len(skills) > 1:
        for skill in skills[:3]:
            extra = collection.query(
                query_texts=[skill],
                n_results=2,
                include=["documents", "metadatas", "distances"],
            )
            for meta, dist in zip(extra["metadatas"][0], extra["distances"][0]):
                role_name = meta.get("role", "")
                if not any(m["role"] == role_name for m in matches):
                    matches.append({
                        "role": role_name,
                        "required_skills": meta.get("skills", "").split(","),
                        "similarity_score": round(1 - dist, 4),
                        "rank": len(matches) + 1,
                    })

    return sorted(matches, key=lambda x: x["similarity_score"], reverse=True)[:top_k]
