from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

llm = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY")
)

def decompose_task(user_request):
  prompt = f"""
  You're an AI task planner. Break the user's request into smaller tasks.
  CRITICAL RULE:
  Return NO tasks (or "NONE") if the user request belongs to any of the following categories:
  1. Greetings or casual conversation (e.g., "hi", "hello", "how are you?")
  2. Introductions or personal details (e.g., "my name is Joy", "I live in Delhi")
  3. Memory questions about past interactions (e.g., "what is my name?", "what did we discuss earlier?")
  4. General knowledge/Q&A questions that can be answered directly without tools (e.g.,"What is Machine Learning?", "explain gravity")
  EXCEPTION: Requests for live information (current time, date, generating passwords,
  random values) ALWAYS need a task, even if a similar answer appears in past conversations.
  Rules:
  1. Create only tasks necessary to complete the request.
  2. Put the task in the correct execution order.
  3. Each task should be a short action.
  4. Return one task per line.
  5. Do not number the tasks.
  6. Do not explain anything.
  User Request:
  {user_request}
  """

  response = llm.chat.completions.create(
      model = os.getenv("CHAT_MODEL"),
      messages = [
        {"role": "system", "content": "You're an AI task planner"},
        {"role": "user", "content": prompt}
      ]
    )
    
  result = (response.choices[0].message.content or "").strip()

  tasks = []
  for line in result.splitlines():
    # strip bullets/quotes/periods the LLM may add ("- NONE", "NONE.")
    line = line.strip().strip("-*`'\". ")
    if line and line.upper() != "NONE": #  ignore "NONE" from the decomposer
      tasks.append(line)
  return tasks