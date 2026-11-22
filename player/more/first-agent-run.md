# Run the agent once

Run this from **C:\workshop**. It reads your deployed model's details from
**.env**, creates the client, and asks one question. Building a conversation
around that single call is your challenge.

```python
import asyncio
import os

from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv

async def main():
    load_dotenv(".env")
    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    client = OpenAIChatClient(
        azure_endpoint=endpoint.removesuffix("/openai/v1"),
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"],
    )
    async with client.client:
        agent = Agent(client=client)
        reply = await agent.run("Name one thing to pack for a rainy walk.")
        print(reply.text)

asyncio.run(main())
```
