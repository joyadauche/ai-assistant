from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY"),
  timeout=120,
  max_retries=2
)

def choose_tool(user_request):
  planner_prompt = f"""
  You're an AI Planner.
  Available tools:
  1. get_current_time
  Use when the user asks for the current date or time.
  2. roll_dice
  Use when the user asks to roll a dice
  3. generate_password
  Use when the user wants a secure password
  if no tool is required, return:
  none
  Return ONLY the tool name.
  User Request: {user_request}
  """

  response = client.chat.completions.create(
    model = os.getenv("CHAT_MODEL"),
    messages = [
      {"role": "system", "content": "You're an AI Planner."},
      {"role": "user", "content": planner_prompt}
    ]
  )

  return response.choices[0].message.content.strip()

def build_tool_descriptions(tools):
  descriptions = ""
  for tool in tools:
    descriptions+=f"""
    Tool: {tool.name}
    Description: {tool.description}
    --------------------
    """

  return descriptions

def planner(user_request, tools):
  tool_descriptions = build_tool_descriptions(tools)
  prompt = f"""
    You're an AI Planner.
    Available tools:
    {tool_descriptions}
    if no tool is required, return:
    none
    Instructions
    1. Select the best tool
    2. Reply only with the tool name
    3. Do not explain
    User Request: {user_request}
    """
  response = client.chat.completions.create(
    model = os.getenv("CHAT_MODEL"),
    messages = [
      {"role": "system", "content": "You're an AI Planner."},
      {"role": "user", "content": prompt}
    ]
  )
  
  tool_name = response.choices[0].message.content

  return tool_name.strip().strip("`'\".").lower()

def generate_response(user_request, tool_result):
  if tool_result is None:
    prompt = user_request
  else:
    prompt = f"""
    The user asked: {user_request}
    A tool was used and returned: {tool_result}
    Use this result to answer the user naturally.
    """
  response = client.chat.completions.create(
    model=os.getenv("CHAT_MODEL"),
    messages=[{"role": "user", "content": prompt}]
  )

  return response.choices[0].message.content