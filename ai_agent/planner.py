from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
  base_url=os.getenv("BASE_URL"),
  api_key=os.getenv("API_KEY")
)

def build_tool_descriptions(tools):
  descriptions = ""
  for tool in tools:
    descriptions+=f"""
    Tool: {tool.name}
    Description: {tool.description}
    --------------------
    """

  return descriptions

def build_task_list(tasks):
  # Tasks are numbered so the planner can reply with a number (TASK: 1)
  # instead of the task's text. LLMs often reword text when repeating it,
  # which would break matching; a number always points to the right task.
  #
  # example function return:
  # 1. Get the current time [pending]
  # 2. Generate a secure password [pending]
  lines = []
  for number, item in enumerate(tasks, start=1):
    lines.append(f"{number}. {item['task']} [{item['status']}]")

  return "\n  ".join(lines)

def planner(state, tools):
  tool_descriptions = build_tool_descriptions(tools)
  task_list = build_task_list(state["tasks"])

#   prompt = f"""
#   You're an AI Planner.
#   Your job is to ONLY decide the next action.
#   User Request:
#   {state["user_request"]}
#   Completed Actions:
#   {state["actions"]}
#   Previous Observations:
#   {state["observations"]}
#   Available Tools:
#   {tool_descriptions}
#   Rules:
#   1. Choose only ONE next action.
#   2. Never repeat an action that has already been completed.
#   3. Use the observations to decide what is still required.
#   4. If the user's request has been completely satisfied, return FINISH.
#   5. Return only the tool name or FINISH.
#   6. Do not explain your answer.
#   """

  prompt = f"""
  You're an AI Planner.
  Your job is to select the next task and the best tool to complete it.
  User Request:
  {state["user_request"]}
  Relevant Previous Memories:
  {state["memories"]}
  Tasks:
  {task_list}
  Completed Actions:
  {state["actions"]}
  Observations:
  {state["observations"]}
  Intermediate Results:
  {state["results"]}
  Available Tools:
  {tool_descriptions}
  Rules:
  1. Select only ONE pending task, by its number.
  2. Select the best available tool for that task.
  3. Do not select a completed task.
  4. Use relevant previous memories for context, but always prefer
  the current observations and results over memories.
  5. If an action failed, reconsider the plan.
  6. If all tasks are completed, return FINISH.
  7. If a tool is required to complete a pending task, return exactly this format:
  TASK: <task number>
  TOOL: <tool>
  8. Do not explain anything.
  9. If the request can be answered directly from standard knowledge
  or from facts about the user in memory, or if the tasks list is empty or None,
  respond only with: FINISH.
  10. NEVER output "TOOL: none" or invent tool names. If there is no valid tool from the available tools, return FINISH.
  11. Memories are from past conversations and may be outdated.
  NEVER use memories for live or changing information (current time, date,
  generated passwords, random values, or any tool result). For these, always use a tool.
  """

  response = client.chat.completions.create(
    model = os.getenv("CHAT_MODEL"),
    messages = [
      {"role": "system", "content": "You're an AI Planner."},
      {"role": "user", "content": prompt}
    ]
  )

  # example planner reply:
  # TASK: 1
  # TOOL: get_current_time

  return (response.choices[0].message.content or "").strip()
  
  # next_action = response.choices[0].message.content

  # return next_action.strip().strip("`'\".").lower()

