from langchain_openai import ChatOpenAI
from langchain.tools import tool
import requests

api_key = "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"

@tool
def get_weather(city: str) -> str : 
    """This is tool for returning current weather of a city"""
    print("Tool Called")
    response_cordi = requests.get(f'https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1')
    data = response_cordi.json()
    lat = data["results"][0]["latitude"]
    lon = data["results"][0]["longitude"]
    response_weather = requests.get(f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&timezone=Asia/Kolkata&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code')
    data_weather = response_weather.json()
    return f'Current weather of {city} is {data_weather["current"]["temperature_2m"]}'

llm = ChatOpenAI(
    model = "gpt-4o",
    api_key = api_key
)

llm_with_tools = llm.bind_tools([get_weather])

prompt = input("Enter prompt")

response = llm_with_tools.invoke(prompt)

tool_map = {
    "get_weather" : get_weather
}

messages = []
messages.append(prompt)
messages.append(response)

if response.tool_calls:
    for tool_call in response.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_output = tool_map[tool_name].invoke(tool_args)
        messages.append({
            "role" : "tool",
            "tool_call_id" : tool_call["id"],
            "content" : tool_output
        })
    final_msg = llm_with_tools.invoke(messages)
    print(final_msg.content)
else:
    print(response.content)