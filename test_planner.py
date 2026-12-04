from planner_responder import choose_tool

user_queries = ["What time is it?", "Generate a password", "Roll a dice", "Explain Python"]

for query in user_queries:
  print(f"{query}: {choose_tool(query)}")