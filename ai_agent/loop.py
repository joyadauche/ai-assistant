import re

from ai_agent.state import *
from ai_agent.planner import *
from ai_agent.task_decomposer import *
from ai_agent.memory import search_semantic_memories, save_memory, save_semantic_memory
from ai_agent.memory_extractor import extract_memory

def parse_decision(decision):
  # The planner picks a task by its number, not its text. LLMs often reword
  # text when repeating it ("Get current time" vs "Get the current time"),
  # so matching on text would fail and the task would never be marked complete.
  # A number always points to the right task in state["tasks"].
  #
  # We search the whole reply instead of reading it line by line, because
  # the LLM doesn't always follow the two-line format. All of these work:
  #   TASK: 1            TASK: 1 TOOL: current_time
  #   TOOL: current_time TASK: 1, TOOL: current_time
  #   task: 2.           tool: `generate_password`

  #  find "TASK:", skip any spaces, then capture one or more digits.
  task_match = re.search(r"TASK:\s*(\d+)", decision, re.IGNORECASE)

  # find "TOOL:", skip any spaces, skip an opening quote or backtick if there is one, then capture the tool name.
  tool_match = re.search(r"TOOL:\s*[`'\"]?([\w-]+)", decision, re.IGNORECASE)

  task_number = int(task_match.group(1)) if task_match else None
  tool = tool_match.group(1) if tool_match else None
  return task_number, tool

def is_valid_pending_task(state, task_number):
  if task_number is None or not 1 <= task_number <= len(state["tasks"]):
    return False
  return state["tasks"][task_number - 1]["status"] == "pending"

async def run_agent_loop(user_request, planner, execute_action, format_answer, tools, client):
  # create initial state
  state = create_state(user_request)

  # retrieve memory (best-effort: never block the agent on it)
  try:
    memories = search_semantic_memories(user_request, top_k=3)
  except Exception as e:
    print(f"Memory lookup failed, continuing without memories: {e}")
    memories = []
  for memory in memories:
    add_memory(state, f"[{memory['created_at']}] User: {memory['user_message']}\nAssistant: {memory['assistant_message']}")
  
  # break the user's request into tasks
  planned_tasks = decompose_task(user_request)

  # store the tasks in state
  for task in planned_tasks:
    add_task(state, task)
  print("\n Task Plan")
  print("-----")
  for item in state["tasks"]:
    print("-", item["task"])

  # the agent loop
  while can_continue(state):
    if all_tasks_completed(state):
      answer = format_answer(state)
      finish(state, answer)
      break

    print(f"\n--- Step {state['current_step'] + 1} ---")

    # the planner decides what to do next
    decision = planner(state, tools)
    print("Planner Decision: ", decision)

    if decision.strip("`'\".").lower() == "finish":
      answer = format_answer(state)
      finish(state, answer)
      break

    # extract task number and tool
    task_number, tool = parse_decision(decision)
    if not tool or not is_valid_pending_task(state, task_number):
      add_result(state, "Invalid planner decision. Pick a pending task number and a tool.")
      next_step(state)
      continue

    state["current_task"] = state["tasks"][task_number - 1]["task"]

    # execute the selected tool
    try:
      observation = await execute_action(tool, state, client)
    except Exception as e:
      observation = f"Error: {e}"
    print("Observation: ", observation)

    # add the selected action/tool to the state
    add_action(state, tool)

    # add the observation to the state
    record_observation(state, tool, observation)

    if not observation.lower().startswith("error"):
      # save the observation as an intermediate result
      add_result(state, observation)
      print("result: ", state["results"])
      complete_task(state, task_number)
    else:
      add_result(state, "The previous action failed. The planner must reconsider.")


    # move to the next iteration
    next_step(state)

  # if the ai agent isn't done with the task but max_steps is reached
  if not state["finished"]:
    answer = format_answer(state)
    finish(state, answer)

  # persist memory (best-effort: the answer is already computed)
  try:
    save_memory(user_request, state["final_answer"])
    fact = extract_memory(user_request, state["final_answer"])
    if fact and fact.strip(".").upper() != "NONE":
      save_semantic_memory(fact)
  except Exception as e:
    print(f"Saving memory failed: {e}")

  return state
