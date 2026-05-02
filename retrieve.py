import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import EMBEDDING_MODEL_NAME, EMBEDDING_PATH

_data = joblib.load(str(EMBEDDING_PATH))
chunks = _data["chunks"]
embeddings = _data["embeddings"]
model = SentenceTransformer(EMBEDDING_MODEL_NAME)


def retrieve_similar_chunks(query, top_k=3):
    query_embedding = model.encode([query])
    similarities = cosine_similarity(query_embedding, embeddings)[0]
    top_k_indices = np.argsort(similarities)[::-1][:top_k]

    result = []
    for idx in top_k_indices:
        result.append(
            {
                "chunk_id": chunks[idx]["chunk_id"],
                "content": chunks[idx]["content"],
                "similarity": float(similarities[idx]),
                "policy_title": chunks[idx].get("policy_title"),
                "section_number": chunks[idx].get("section_number"),
                "section_name": chunks[idx].get("section_name"),
                "page_number": chunks[idx].get("page_number"),
            }
        )
    return result


def build_context(retrieved_chunks):
    context = ""
    for c in retrieved_chunks:
        context += f"""
-----------------------------
Chunk ID: {c['chunk_id']}
Policy Title: {c['policy_title']}
Section: {c['section_name']}
Page: {c['page_number']}

{c['content']}

Cite: Chunk {c['chunk_id']}
-----------------------------
"""
    return context.strip()


if __name__ == "__main__":
    print(f"Loaded embeddings from {EMBEDDING_PATH}")
    query = "Is there a policy regarding to dress code in the workplace?"
    similar_chunks = retrieve_similar_chunks(query, top_k=3)
    for i, chunk in enumerate(similar_chunks):
        print(f"Rank {i+1}:")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Similarity: {chunk['similarity']:.4f}")
        print(f"policy Title: {chunk['policy_title']}")
        print(f"Section Name: {chunk['section_name']}")
        print("-" * 50)
