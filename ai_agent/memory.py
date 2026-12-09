import json
import sqlite3
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()

DATABASE = Path(__file__).parent.parent / "memory.db"

embedding_client = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY")
)

def create_database():
  connection = sqlite3.connect(DATABASE)
  cursor = connection.cursor()

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS memories (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_message TEXT,
  assistant_message TEXT,
  embedding TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  )
  """)

  connection.commit()
  connection.close()

def create_embedding(text):
  response = embedding_client.embeddings.create(
      model=os.getenv("EMBEDDING_MODEL"),
      input=text
    )
  
  return response.data[0].embedding

def cosine_similarity(vector1, vector2):
  v1 = np.array(vector1)
  v2 = np.array(vector2)

  if v1.shape != v2.shape:
    return 0.0  # stored with a different embedding model

  norm = np.linalg.norm(v1) * np.linalg.norm(v2)
  if norm == 0:
    return 0.0

  return float(np.dot(v1, v2) / norm)

def save_memory(user_message, assistant_message):
  text = user_message + "\n" + assistant_message
  embedding = create_embedding(text)

  connection = sqlite3.connect(DATABASE)
  cursor = connection.cursor()

  cursor.execute("""
  INSERT INTO memories (
  user_message, assistant_message, embedding
  )
  VALUES(?,?,?)
  """,
  (user_message, assistant_message, json.dumps(embedding))
  )

  connection.commit()
  connection.close()

# user query() ->create user query embedding -> 
# compare it with stored embeddings -> calculate similarity -> find relevant memories
def search_semantic_memories(query, top_k=3, threshold=0.50):
  query_embedding = create_embedding(query)

  connection = sqlite3.connect(DATABASE)
  cursor = connection.cursor()

  cursor.execute("""
    SELECT user_message, assistant_message, embedding, created_at FROM memories
    """
  )
  rows = cursor.fetchall()
  connection.close()

  results = []

  for (user_message, assistant_message, embedding_json, created_at) in rows:
    memory_embedding = json.loads(embedding_json)
    score = cosine_similarity(query_embedding, memory_embedding)

    if score < threshold:
      continue

    results.append({
      "user_message": user_message,
      "assistant_message": assistant_message,
      "created_at": created_at,
      "score": score
    })
      
  results.sort(key=lambda item: item["score"], reverse=True)

  return results[:top_k]

def save_semantic_memory(fact):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    embedding = create_embedding(fact)

    cursor.execute("""
    INSERT INTO memories (
    user_message, assistant_message, embedding
    )
    VALUES(?,?,?)
    """,
    (fact, "", json.dumps(embedding))
    )

    connection.commit()
    connection.close()

    


