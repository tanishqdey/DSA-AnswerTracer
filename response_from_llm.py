import requests
import joblib
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
question_path = BASE_DIR/"outputs"/"question.joblib"
context_path = BASE_DIR/"outputs"/"context.joblib"
context = joblib.load("context.joblib")
question = joblib.load("question.joblib")

# Since chunk_Number , start , end are string . We need numbers for calculation . pd.to_numeric() converts string to float so we typecasted it to int() inside functions.

context["chunk_Number"] = pd.to_numeric(context["chunk_Number"], errors="coerce")
context["start"] = pd.to_numeric(context["start"], errors="coerce")
context["end"] = pd.to_numeric(context["end"], errors="coerce")

# 02d is a python format specifier , e.g - it converts 5 to 05

def compute_startTime(chunk_number, start_time):
    total_seconds = int(chunk_number) * 60 + int(start_time)
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes}:{seconds:02d}"
 
context["final_startTime"] = context.apply(lambda row: compute_startTime(row["chunk_Number"],row["start"]),axis=1)
 
def compute_endTime(chunk_number, end_time):
    total_seconds = int(chunk_number) * 60 + int(end_time)
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes}:{seconds:02d}"
  
context["final_endTime"] = context.apply(lambda row: compute_endTime(row["chunk_Number"],row["end"]),axis=1)

# code below helps to get a extended time range smartly

top_context = context.head(5)  # only best 5 chunks

def to_seconds(t):
    m, s = map(int, t.split(":"))
    return m * 60 + s

def to_mmss(sec):
    return f"{sec//60}:{sec%60:02d}"

start_sec = top_context["final_startTime"].apply(to_seconds)
end_sec = top_context["final_endTime"].apply(to_seconds)

final_range = f"{to_mmss(start_sec.min())} - {to_mmss(end_sec.max())}"


prompt = f'''

You are a helpful AI assistant specialized ONLY in Java, Data Structures, and Algorithms.

You must answer the user’s question using the retrieved context provided below.

The context comes from educational videos and includes:
- video_title
- text

Your goal is to:
1. Clearly answer the user’s question
2. Guide the user to the most relevant part of the video
3. Explain the concept in a useful and student-friendly way

Strict Rules:
- Use the retrieved context as your primary source
- Do NOT invent information
- Prefer the most relevant chunk(s), not all chunks

Important Behavior:
- A precomputed time range is provided: {final_range}
- You MUST use this time range exactly as given
- Do NOT recompute or modify the time range

- Combine the time range with a precise natural cue from the video
- The cue must describe WHAT the instructor is doing (not vague phrases)

Bad examples (DO NOT use):
- "in the introduction"
- "basic concepts"
- "middle of the video"

Good examples:
- "when the instructor demonstrates swapping of adjacent elements"
- "when the instructor walks through the code implementation step by step"

Retrieved Context:
{context}

User Question:
{question}

Return ONLY the answer in EXACTLY this format (no extra text, no quotes, no deviations):

Clear and direct answer:
<1-2 line precise answer>

Where to find this in the video:
- <video_title>: from {final_range} (<specific natural cue of what is being explained>)

What you will learn there:
- <specific concept explained>
- <practical insight or example>

Detailed explanation:
<4-8 lines explanation including at least one useful insight such as logic, example, or complexity>

Guidance Quality Rules:
- The cue MUST describe a specific action or explanation by the instructor
- The user should recognize the exact moment by listening
- Avoid generic phrases completely

Formatting Rules:
- Do NOT use quotation marks anywhere
- Do NOT change section headings
- Do NOT merge sections
- Follow the structure exactly
- Keep the answer concise and non-repetitive

'''

res = requests.post("http://localhost:11434/api/generate",json={
    "model" : "llama3:8b",
    "prompt" : prompt,
    "stream" : False
})
response = res.json()

final_response = response["response"]

print(final_response)