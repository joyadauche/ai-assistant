import asyncio
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI, OpenAI, APITimeoutError

from time_mcp.mcp_client import connect, disconnect, discover_tools

from ai_agent.planner import planner
from ai_agent.executor import execute_action
from ai_agent.loop import run_agent_loop
from ai_agent.answer import format_answer
from ai_agent.memory import create_database

load_dotenv()

llm = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

# def format_answer(state):
#     prompt = f"""
#     The user asked:
#     {state["user_request"]}
    
#     Actions performed:
#     {state["actions"]}

#     Observations:
#     {state["observations"]}

#     Answer the user naturally.
#     Do not mention internal planning.
#     Do not mention state.
#     Do not mention tools.
#     """

#     response = llm.chat.completions.create(
#         model = os.getenv("CHAT_MODEL"),
#         messages = [
#           {"role": "user", "content": prompt}
#         ]
#       )
      
#     return response.choices[0].message.content.strip()


async def main():
    create_database()
    mcp = await connect()
    
    try:
        tools = await discover_tools(mcp)

        print("\nAvailable tools")
        print("---------------")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")
        print()

        user_request = input("\nUser: ")

        state = await run_agent_loop(
            user_request,
            planner,
            execute_action,
            format_answer,
            tools,
            mcp
        )

        print()
        print("Final Answer")
        print("---------------")
        print(state["final_answer"])
        

    except APITimeoutError:
        print("\nThe model took too long to respond. Please try again.")

    finally:
        await disconnect(mcp)


if __name__ == "__main__":
    asyncio.run(main())