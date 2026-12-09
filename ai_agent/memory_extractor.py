from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY")
)

def extract_memory(user_message, assistant_message):
  prompt = f"""
  You're a memory extraction system.
  Read the conversation below and determine whether
  it contains useful long-term information about the user.
  User:
  {user_message}
  Assistant:
  {assistant_message}
  Store information only if it would be useful in future conversations.
  Useful information includes:
  - preferences
  - interests
  - goals
  - skills
  - projects
  - important user facts
  DO NOT store:
  - temporary questions
  - current time
  - random calculations
  - one-time requests
  - tool results
  - casual conversation

  if useful information exists,
  return ONLY the fact that should be remembered.

  if there is nothing useful to remember,
  return: NONE
  """

  response = client.chat.completions.create(
    model = os.getenv("CHAT_MODEL"),
    messages = [
      {"role": "system", "content": "You extract useful long-term memories."},
      {"role": "user", "content": prompt}
    ]
  )

  return (response.choices[0].message.content or "").strip()
