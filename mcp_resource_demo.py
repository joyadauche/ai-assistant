from fastmcp import Client
import asyncio
from pathlib import Path

# WEATHER_SERVER_PATH = Path(__file__).parent / "weather_mcp" / "server.py"
WEATHER_SERVER_URL = "http://127.0.0.1:8000/mcp"

async def main():
  client = Client(WEATHER_SERVER_URL)

  await client.__aenter__()

  try:
    resources = await client.list_resources()
    print("\nAvailable Resources")
    print("-----------")

    for resource in resources:
      print(resource.uri)

    result = await client.read_resource("weather://cities")

    print("\nResource Content")
    print("-----------")
    print(result[0].text)
  finally:
    await client.__aexit__(None, None, None)

if __name__ == "__main__":
  asyncio.run(main())