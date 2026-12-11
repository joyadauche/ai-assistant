from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio


from mcp_manager import (
    create_tool_registry,
    close_servers
)

from planner import planner
from executor import execute_action
from loop import run_agent_loop
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).parent

TIME_SERVER = BASE_DIR / "time_mcp" / "server.py"
# WEATHER_SERVER = BASE_DIR / "weather_mcp" / "server.py"
WEATHER_SERVER = "http://127.0.0.1:8000/mcp"

servers = [
    TIME_SERVER,
    WEATHER_SERVER
]

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def format_answer(state):

    prompt = f"""
The user asked:

{state["user_request"]}

Actions performed:

{state["actions"]}

Observations:

{state["observations"]}

Answer the user naturally.

Do not mention internal planning.
Do not mention state.
Do not mention tools.
"""

    response = client.chat.completions.create(
        model=os.getenv("CHAT_MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


async def main():
    clients, tool_registry = (
    await create_tool_registry(
        servers
    )
    )

    #client = await connect()

    #tools = await discover_tools(client)

    tools = [
    entry["tool"]
    for entry in tool_registry.values()
    ]


    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)

    user_request = input("\nUser : ")

    state = await run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    tool_registry
    )


    print()
    print("Final Answer:")
    print(state["final_answer"])

    await close_servers(clients)


if __name__ == "__main__":
    asyncio.run(main())