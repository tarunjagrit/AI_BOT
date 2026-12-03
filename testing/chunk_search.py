#importing necessary libraries
import json
import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy as np

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
Vector_store_file = os.getenv("VECTOR_STORE_FILE")


# Convert text into embedding
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )

    return response.data[0].embedding


# Calculate cosine similarity
def cosine_similarity(vec1, vec2):
    dot_product = np.dot(vec1, vec2)

    lenA = np.linalg.norm(vec1)
    lenB = np.linalg.norm(vec2)

    return dot_product / (lenA * lenB)


# Add embeddings to chunks
def embed_documents(chunks):
    for chunk in chunks:
        chunk["vector"] = get_embedding(chunk["text"])

    return chunks 

# Load documents from knowledge base
def load_documents(folder=KB_FOLDER):
    documents = []

    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append({
                "source": filename,
                "text": f.read()
            })

    return documents


# Search documents using semantic similarity
def search(query, chunks, top_k=3):

    query_vector = get_embedding(query)

    results = []

    for chunk in chunks:
        score = cosine_similarity(
            query_vector,
            chunk["vector"]
        )

        results.append({
            "score": score,
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "size": len(chunk["text"])
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]


#testing 
def test(user_query, chunks, top_k=3):

    print(f"User Query: {user_query}")

    results = search(
        user_query,
        chunks,
        top_k
    )

    for r in results:
        print(
            f"{r['score']:.4f} | "
            f"{r['source']} | "
            f"{r['size']} chars"
        )
        #print(f"   Text: {r['text']}\n")


#takes one file and splits it into chunks. one section = 1 chunk.
def chunk_document(document):
    chunks=[]
    chunk_id = 0

    for part in document["text"].split("\n\n"):
        if part.strip():
            chunks.append({
                "source": document["source"],
                "chunk_id": len(chunks),
                "text": part.strip()
                
            })
            chunk_id += 1

    return chunks

def save_vector_store(chunks):
    with open(Vector_store_file, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)


def load_vector_store():
 
    with open(Vector_store_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    return chunks
def create_chunks():
    documents = load_documents()
    chunks = []
    for doc in documents:
        chunks.extend(chunk_document(doc))
    return chunks

chunks = []

if os.path.exists(Vector_store_file):
    print(f"Loading vector store from {Vector_store_file}")
    chunks = load_vector_store()
else:
    print(f"Creating vector store from {KB_FOLDER}")
    chunks = create_chunks()
    chunks = embed_documents(chunks)
    save_vector_store(chunks)
    print(f"Created vector store and saved to {Vector_store_file}")



print(f"We gave embeddings to {len(chunks)} chunks")

user_query = "how many paid leave days are there?"

test(user_query, chunks, top_k=3)

