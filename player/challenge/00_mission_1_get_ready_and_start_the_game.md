# Challenge 1: Pick Up the Trail

{{ game_story }}

**Where am I, and what should I do first?** Build a Python agent that can
answer both questions for your nickname. A plausible landmark in
{{ game_city }} is not enough: the answer must come from your assigned quest.

![Your Python agent connects to the game server, Agent42, and the City Guide](../assets/illustration-welcome-what-you-build.webp)

## What you have

Open Visual Studio Code from the Windows desktop. Your workspace is
**C:\workshop**, with Python and Microsoft Agent Framework ready to use.
The chat model is **already deployed** in your [Microsoft Foundry](https://ai.azure.com)
project. Collect its Azure OpenAI endpoint, API key, and exact chat deployment
name for the existing **C:\workshop\\.env** file. You don't need to deploy a model.

Choose a nickname on this page to get your game credentials. These identify
your player to the game, not your agent to the model:

```env
GAME_MCP_URL={{ game_mcp_url }}
GAME_API_KEY={{ player_api_key }}
```

## Objectives

1. **Build a chat loop for your agent.** Use [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/overview/)
   to build a terminal chat with your deployed model. You should be able to ask
   a question, get a reply, and ask a follow-up in the same session without
   restarting the program.

   > **Hint:** Try a question that needs no tools, such as “Name one thing to
   > pack for a rainy walk.” Then ask “Why that item?” Can your agent answer
   > without you naming the item again?

   [Coding hint: run the agent once](#more-first-agent-run)

2. **Connect to the Game MCP Server.** Load the `game_play_prompt` instructions
   over Streamable HTTP. Give your agent both those instructions and the game
   tools on the same connection.

   > **Hint:** [MCP](#more-mcp) gives the agent tools as well as instructions.
   > The game expects a bearer token on its connection.

   [Coding hint: connect over Streamable HTTP](#more-first-game-connection)

3. **Start the game.** Ask your agent to start or resume your quest. If it
   asks for confirmation, reply in the same session. What does the game tell
   you about your starting point and first mission?

   [Expected outcome](#more-first-quest-outcome)

## Microsoft Learn resources

- [Microsoft Foundry](https://learn.microsoft.com/azure/foundry/) — find your project and model deployment.
- [Microsoft Agent Framework overview](https://learn.microsoft.com/agent-framework/overview/) — see how agents use models and tools.
- [Model Context Protocol tools](https://learn.microsoft.com/agent-framework/agents/tools/hosted-mcp-tools) — learn how agents use tools published by an MCP server.

## Your agent at a glance

![A city map traces four stops in agent.py: the Foundry client, the Game MCP connection, game instructions and tools, and a repeating chat session beside a “Quest started” flag.](../assets/illustration-first-quest-agent.png)

## Completion check

Ask your agent the two opening questions. Compare its reply with **Story so
far**, available under **Quest started** in **Your Quest**. They should describe
the same starting place and first mission. Leave the first move for Challenge 2.
