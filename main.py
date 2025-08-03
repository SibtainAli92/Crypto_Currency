import os
from dotenv import load_dotenv
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, function_tool
from agents.run import RunConfig
import asyncio
import requests


# Load the environment variables from the .env file
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

# Check if the API key is present; if not, raise an error
if not gemini_api_key:
    raise ValueError("Error: GEMINI_API_KEY not found. Ensure it is correctly set in the .env configuration file.")

#Reference: https://ai.google.dev/gemini-api/docs/openai
external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)

config = RunConfig(
    model=model,
    model_provider=external_client,
    tracing_disabled=True
)

@function_tool
def get_crypto_api():
    response = requests.get("https://api.binance.com/api/v3/ticker/price")
    data = response.json()
    return data 

agent = Agent(
    name="Crypto Info Agent",
    instructions="You are an intelligent assistant capable of providing real-time cryptocurrency prices upon request.",
    tools=[get_crypto_api],
    model=model
)

async def main():
    result = await Runner.run(agent, "Please provide the most recent Bitcoin price.", 
                              run_config=config
                              )
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())