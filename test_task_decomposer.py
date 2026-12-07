from ai_agent.task_decomposer import decompose_task

user_request = "Generate a password and tell me the current time."
tasks = decompose_task(user_request)
print("Generated Tasks")
print("----------")
for task in tasks:
  print(task)

user_request = "Tell me the current time, generate a secure password and explain Python."
tasks = decompose_task(user_request)
print("Generated Tasks")
print("----------")
for task in tasks:
  print(task)