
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


# Load documents from knowledge base
def load_document_embeddings():
    document_embeddings = []

    for filename in os.listdir(KB_FOLDER):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(KB_FOLDER, filename)

        with open(path, "r", encoding="utf-8") as f:
            document_embeddings.append({
                "source": filename,
                "text": f.read()
            })

    return document_embeddings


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


# Add embeddings to documents
def embed_documents(document_embeddings):
    for doc in document_embeddings:
        doc["vector"] = get_embedding(doc["text"])

    return document_embeddings


# Search documents using semantic similarity
def search_documents(query, document_embeddings, top_k=3):

    query_vector = get_embedding(query)

    results = []

    for doc in document_embeddings:
        score = cosine_similarity(
            query_vector,
            doc["vector"]
        )

        results.append({
            "score": score,
            "source": doc["source"],
            "text": doc["text"],
            "size": len(doc["text"])
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]


def test(user_query, documents, top_k=3):

    print(f"User Query: {user_query}")

    results = search_documents(
        user_query,
        documents,
        top_k
    )

    for r in results:
        print(
            f"{r['score']:.4f} | "
            f"{r['source']} | "
            f"{r['size']} chars"
        )


documents = load_document_embeddings()

documents = embed_documents(documents)

print(f"We gave embeddings to {len(documents)} documents")

user_query = "how many days i will get for maternity leave?"

test(user_query, documents, top_k=3)
