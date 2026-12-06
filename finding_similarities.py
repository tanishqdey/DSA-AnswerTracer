import pandas as pd
import numpy as np
import requests
# import ast
from sklearn.metrics.pairwise import cosine_similarity
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

embeddings_path = BASE_DIR/"outputs"/"chunks_with_embeddings.joblib"

df = joblib.load(embeddings_path)

# df = read_excel("DSML_data.xlsx")
# df["embedding"] = df["embedding"].apply(ast.literal_eval)

# why .apply(ast.literal_eval) ?

# Since we are reading excel and recreating dataframe from it for fast access , excel stores embedding as strings instead of python object .
# So , by using it we convert that strings to python object in only the dataframe without manipulating excel data .

# If we use joblib , no need of this .

def create_embedding(text):
    res = requests.post(
        "http://localhost:11434/api/embed",
        json={"model": "nomic-embed-text", "input": text},
    )
    data = res.json()
    
    if "embeddings" not in data:
        raise Exception(f"Error : {data}")
    
    return data["embeddings"]

question = input("Ask a question : ")
question_path = BASE_DIR/"outputs"/"question.joblib"
joblib.dump(question,question_path)

question_embedding = create_embedding(question)

similarities = cosine_similarity(np.vstack(df["embedding"]),np.vstack(question_embedding))  

  
# why np.vstack ?

# Cosine Similarity function should have 2D arrays as parameters , but embeddings are multi-dimensional . So, np.vstack converts a multi-dimensional array into 2-dimensional array

top_result_indices = similarities.flatten().argsort()[::-1][0:10]

# what does argsort do ?

# It gives the indices of the rows with most embeddings similarities to question embedding in ascending order. Most similar is at last and least similar at first .
# That's why we used [::-1] it changes to descending order . Most similar at first and least similar at last .
# [0:10] gives me top 10 similar rows out of the big result we got .

# why .flatten() ?

# without this , multi-dimensional index error will occur during .loc[]
# flatten() converts that to 1D array for slicing

print(top_result_indices)

top_results = df.loc[top_result_indices].drop(columns=["embedding"]).copy()
print(top_results)

# print(top_results[["start","end","text","video_title"]])

context_path = BASE_DIR/"outputs"/"context.joblib"

joblib.dump(top_results,context_path)
