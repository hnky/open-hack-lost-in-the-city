# Connect the server and load its instructions

Keep the Foundry client you built in objective 1. It lets your agent talk
to the model. Now add a second connection so your agent can talk to the game.

The game server provides two things: **instructions** that tell the agent
the rules, and **tools** it can call to start your quest or check where you are.
In your main function, use the code below after you create the Foundry client.

```python
import os
from agent_framework import Agent, MCPStreamableHTTPTool

game = MCPStreamableHTTPTool(
    name="Game",
    url=os.environ["GAME_MCP_URL"],
    static_headers={"Authorization": f"Bearer {os.environ['GAME_API_KEY']}"},
)
async with client.client, game:
    instructions = await game.get_prompt("game_play_prompt")
    player = Agent(client=client, instructions=instructions, tools=[game])
    # Run the player here while the game connection is open.
```

Keep game requests inside the connection block so the tools are still
available when you ask the player to start.

