# Standalone A2A code sample

Save this standalone A2A client as **C:\workshop\try_agent42.py**:

```python
import asyncio
import os

import httpx
from agent_framework.a2a import A2AAgent
from dotenv import load_dotenv


async def main():
    load_dotenv()
    journey = input("Enter your mission's origin, destination, and travel conditions: ")
    headers = {"Authorization": "Bearer " + os.environ["GAME_API_KEY"]}
    async with httpx.AsyncClient(headers=headers, timeout=60.0) as client:
        async with A2AAgent(name="Agent42", url=os.environ["AGENT42_URL"],
                            http_client=client) as agent42:
            reply = await agent42.run(f"How should I travel? {journey}")
            print(reply.text)


if __name__ == "__main__":
    asyncio.run(main())
```

Run it from **C:\workshop**:

```powershell
python try_agent42.py
```
