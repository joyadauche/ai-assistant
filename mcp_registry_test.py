import asyncio
from pathlib import Path

from mcp_manager import (
    create_tool_registry,
    close_servers,
    run_tool
)

BASE_DIR = Path(__file__).parent

TIME_SERVER = BASE_DIR / "time_mcp" / "server.py"
# WEATHER_SERVER = BASE_DIR / "weather_mcp" / "server.py"
WEATHER_SERVER = "http://127.0.0.1:8000/mcp"

async def main():

    servers = [
        TIME_SERVER,
        WEATHER_SERVER
    ]

    clients, tool_registry = (
        await create_tool_registry(
            servers
        )
    )

    try:

        print("\nAvailable Tools")
        print("----------------")

        for tool_name in tool_registry:
            print(tool_name)

        result = await run_tool(
            tool_registry,
            "get_weather",
            {"city": "Delhi"}
        )

        print("\nTool Result:")
        print(result)

    finally:

        await close_servers(
            clients
        )


if __name__ == "__main__":
    asyncio.run(main())