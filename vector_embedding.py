import json

import joblib
import numpy as np
from sentence_transformers import SentenceTransformer

from config import CHUNKS_JSON_PATH, EMBEDDING_MODEL_NAME, EMBEDDING_PATH

with open(CHUNKS_JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

chunks = data["chunks"]

model = SentenceTransformer(EMBEDDING_MODEL_NAME)

# Extract only text content
texts = [chunk["content"] for chunk in chunks]

# Create embeddings
print("Generating embeddings...")
embeddings = model.encode(texts, show_progress_bar=True)

# Convert to numpy array to ensure compatibility
embeddings = np.array(embeddings)

# Save everything
joblib.dump({
    "chunks": chunks,
    "embeddings": embeddings
}, str(EMBEDDING_PATH))

print(f"Saved embeddings to {EMBEDDING_PATH}")
print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)
