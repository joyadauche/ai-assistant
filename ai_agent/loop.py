from ai_agent.state import *
from ai_agent.planner import *

async def run_agent_loop(user_request, planner, execute_action, format_answer, tools, client):
  # create initial state
  state = create_state(user_request)

  # the agent loop
  while can_continue(state):
    # the planner decides what to do next
    action = planner(state, tools)
    print("Planner Selected: ", action)

    if action.lower() == "finish":
      answer = format_answer(state)
      finish(state, answer)
      break

    # execute the action
    observation = await execute_action(action, state, client)

    # add action to the state
    add_action(state, action)

    # add the observation to the state
    record_observation(state, action, observation)

    # move to the next iteration
    next_step(state)

  if not state["finished"]:
    finish(state, format_answer(state))

  return state
