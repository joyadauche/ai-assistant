import asyncio
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI, APITimeoutError

from time_mcp.mcp_client import connect, disconnect, discover_tools, execute_tool
from planner_responder import planner, generate_response

load_dotenv()

# llm = AsyncOpenAI(
#     base_url=os.getenv("BASE_URL"),
#     api_key=os.getenv("API_KEY"),
# )


async def main():
    mcp = await connect()
    try:
        tools = await discover_tools(mcp)

        print("\nAvailable tools")
        print("---------------")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")
        print()

        user_request = input("User: ")
        tool_name = planner(user_request, tools)
        print("\nPlanner selected:", tool_name)

        tool_result = None
        if tool_name != "none":
            tool_result = await execute_tool(mcp, tool_name)

        final_answer = generate_response(
            user_request,
            tool_result.content[0].text if tool_result else None
        )

        print()
        print(final_answer)

    except APITimeoutError:
        print("\nThe model took too long to respond. Please try again.")

    finally:
        await disconnect(mcp)


if __name__ == "__main__":
    asyncio.run(main())