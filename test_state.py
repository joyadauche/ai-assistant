from ai_agent.state import *

state = create_state("Generate a password and tell me the current time.")
print("Initial State:")
print(state)

add_action(state, "generate_password")
record_observation(state, "generate_password", "Password: Xyz123")
next_step(state)

print("\nThe state after the 1st iteration:")
print(state)

finish(state, "Password:Xyz123\nCurrent Time: 10.35 AM")
print("\nFinal State:")
print(state)