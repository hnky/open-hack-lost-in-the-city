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
name for your chat loop. You don't need to deploy a model.

## Objectives

### Objective 1:

**Build a chat loop for your agent.**

Use [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/overview/)
to build a terminal chat with your deployed model. You should be able to ask
a question, get a reply, and ask a follow-up in the same session without
restarting the program.

> **Hint:** Try a question that needs no tools, such as “Name one thing to
> pack for a rainy walk.” Then ask “Why that item?” Can your agent answer
> without you naming the item again?

[Coding hint: run the agent once](#more-first-agent-run)

**What you've done:**

- Built a terminal chat loop with Microsoft Agent Framework.
- Connected your agent to the deployed chat model in Microsoft Foundry.
- Confirmed the agent can explain its previous answer when you ask a follow-up.

### Objective 2:

**Connect to the Game MCP Server.**

Load the `game_play_prompt` instructions over Streamable HTTP. Give your agent
both those instructions and the game tools on the same connection.

Add these two lines to the existing **C:\workshop\\.env** file so your
agent can connect to the game as **{{ player_name }}**:

```env
GAME_MCP_URL={{ game_mcp_url }}
GAME_API_KEY={{ player_api_key }}
```

> **Hint:** [MCP](#more-mcp) gives the agent tools as well as instructions.
> The game expects a bearer token on its connection.

[Coding hint: connect over Streamable HTTP](#more-first-game-connection)

**What you've done:**

- Connected to the Game MCP Server with your player key.
- Loaded `game_play_prompt` and made the game tools available to your agent.

### Objective 3:

**Start the game.**

Ask your agent to start or resume your quest. If it asks for confirmation,
reply in the same session. What does the game tell you about your starting
point and first mission?

[Expected outcome](#more-first-quest-outcome)

**What you've done:**

- Started or resumed your assigned quest through your agent.
- Confirmed the agent's starting location and first mission match **Story so far** under **Quest started** in **Your Quest**.

## Microsoft Learn resources

- [Microsoft Foundry](https://learn.microsoft.com/azure/foundry/) — find your project and model deployment.
- [Microsoft Agent Framework overview](https://learn.microsoft.com/agent-framework/overview/) — see how agents use models and tools.
- [Model Context Protocol tools](https://learn.microsoft.com/agent-framework/agents/tools/hosted-mcp-tools) — learn how agents use tools published by an MCP server.

## Your agent at a glance

```diagram-read
You (terminal chat)
        ↕ questions and replies
Python agent (agent.py)
        ├── chats with ────── Microsoft Foundry: deployed chat model
        └── uses MCP tools ── Game MCP Server: your quest
```

The model helps your agent decide which tool to call. The game server
supplies the rules through `game_play_prompt` and returns your actual
location and mission when the agent calls a game tool.

## Completion check

Type `START` in your terminal chat. Confirm if asked. Compare the response
with the opening and first mission recorded for **{{ player_quest }}**:

```output-read
You:
START

Agent:
Welcome, {{ player_name }}. Your quest is ready. Do you want to start?

You:
Yes

Agent:
{{ player_opening }}

{{ player_first_mission }}
```

**Stop at the transport question.** If your agent told your assigned quest's
opening story and is waiting for your choice, you've completed Challenge 1.
In Challenge 2, you'll connect Agent42 and type `HELP` in this same chat to
ask for route advice before you choose how to travel.
