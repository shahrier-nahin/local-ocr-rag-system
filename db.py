import os
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

chroma_client = chromadb.PersistentClient(path="vector_db")
collection = chroma_client.get_or_create_collection("ocr_docs")

TEXT_DIR = "output/text"

doc_id = 0

for file in os.listdir(TEXT_DIR):

    with open(os.path.join(TEXT_DIR, file), "r", encoding="utf-8") as f:
        text = f.read()

    if len(text.strip()) == 0:
        continue

    embedding = model.encode(text).tolist()

    collection.add(
        ids=[str(doc_id)],
        documents=[text],
        embeddings=[embedding],
        metadatas=[{"file": file}]
    )

    doc_id += 1
    print(f"Stored: {file}")

print("VECTOR DB READY")