from pymongo import MongoClient
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)
db = client["voice_assistant"]
collection = db["kb"]

def insert_sample_data(file_path="sample_kb.csv"):
    df = pd.read_csv(file_path)
    docs = []
    for _, row in df.iterrows():
        docs.append({"question": str(row["question"]).strip(), "answer": str(row["answer"]).strip()})
    if collection.count_documents({}) == 0:
        collection.insert_many(docs)
        print("Sample data inserted into MongoDB ✅")
    else:
        print("Data already exists in MongoDB ℹ️")

def search_kb(query):
    # exact substring or regex case-insensitive search over 'question'
    if not query or not query.strip():
        return None
    q = {"question": {"$regex": query, "$options": "i"}}
    result = collection.find_one(q)
    if result:
        return result.get("answer")
    return None
