import numpy as np
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

def get_embedding(text):
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(vec1, vec2):
    dot_product = np.dot(vec1, vec2)
    lenA= np.linalg.norm(vec1)
    lenB= np.linalg.norm(vec2)

    return dot_product / (lenA * lenB)

text1= "i love tesla"
text2= "i love maruti"


similarity = cosine_similarity(get_embedding("i dont like this food"), get_embedding("italy is my favorite place"))
print(similarity)