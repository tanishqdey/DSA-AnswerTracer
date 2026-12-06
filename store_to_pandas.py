import os
import pandas as pd
import json
import joblib
from pathlib import Path

files = sorted(os.listdir("embeddings"))
full_data = []

for file in files:
    chunks = sorted(os.listdir(f"embeddings/{file}"))
    for chunk in chunks:
        with open(f"embeddings/{file}/{chunk}","r") as f:
            data = json.load(f)
            for text in data :
                full_data.append(text) 
                
                
df = pd.DataFrame.from_records(full_data)

BASE_DIR = Path(__file__).resolve().parent.parent
DSML_data_path = BASE_DIR/"outputs"/"DSML_data_path.xlsx"

df.to_excel(DSML_data_path,index=False)

embeddings_path = BASE_DIR/"outputs"/"chunks_with_embeddings.joblib"

joblib.dump(df,embeddings_path)

print(df)
print(df.shape)