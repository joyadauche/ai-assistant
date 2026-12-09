from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

llm = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY")
)

def format_answer(state):
  prompt = f"""
  The user asked:
  {state["user_request"]}

  Relevant Previous Memories:
  {state["memories"]}

  Tasks:
  {state["tasks"]}
  
  Actions performed:
  {state["actions"]}

  Observations:
  {state["observations"]}

  Intermediate results:
  {state["results"]}

  Use relevant previous memories for context, but always prefer
  the current observations and results over memories.
  Memories are from past conversations, each marked with the date it was saved.
  Never present old tool results from memories (times, dates, passwords,
  random values) as current. Only use the current observations for those.
  Only mention previous conversations if the user asks about them.
  Give the user a natural and concise answer.
  Do not mention:
  - planner
  - agent loop
  - MCP
  - internal state
  - tools
  - internal reasoning
  """

  response = llm.chat.completions.create(
      model = os.getenv("CHAT_MODEL"),
      messages = [
        {"role": "user", "content": prompt}
      ]
    )
    
  return (response.choices[0].message.content or "").strip()