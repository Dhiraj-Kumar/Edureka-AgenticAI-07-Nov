from mcp.server import MCPServer
from dotenv import load_dotenv
import requests
import os

load_dotenv()

mcp = MCPServer("Demo Server")

@mcp.tool()
def getWeatherData(city: str):
    """
    Get the current weather for a city using openweathermap api
    """
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": os.getenv("WEATHER_API_KEY"),
        "units": "metric"
    }

    response = requests.get(url, params)
    
    if response.status_code != 200:
        # return f"Unable to fetch data from weather api"
        return response.json()
    return response.json()


if __name__=="main":
    # mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
    mcp.run()