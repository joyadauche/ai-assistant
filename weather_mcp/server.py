from fastmcp import FastMCP
import sys


mcp = FastMCP("Weather Server")


@mcp.tool()
def get_weather(city: str):
    """
    Return weather information for a city.
    """

    weather_data = {
        "Delhi": "Sunny, 32°C",
        "Paris": "Cloudy, 9°C",
        "Sydney": "Rainy, 29°C",
        "London": "Partly cloudy, 15°C"}

    return weather_data.get(
        city,
        "Weather data not available."
    )

@mcp.resource("weather://cities")
def available_cities():
    return """
    Available Cities:
    Delhi
    Paris
    Sydney
    London
    """

@mcp.prompt()
def weather_report(city: str):
    return f"""
    Create a concise weather report for {city}.

    Include:
    1. Current weather
    2. Temperature
    3. A short recommendation
    """
    

if __name__ == "__main__":
    print(
        "Starting Weather MCP Server...",
        file=sys.stderr
    )

    # mcp.run()
    mcp.run(
      transport="http",
      host="127.0.0.1",
      port=8000
    )