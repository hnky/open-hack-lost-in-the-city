# Challenge 2: Find a Route with Agent42

Challenge 1 ended with a question: should you drive, walk, or bike to the
first checkpoint in **{{ player_quest }}**? In this challenge, connect your
Python agent to **Agent42**, the transport specialist.

Once connected, type `HELP` in your terminal chat. Your agent sends Agent42
your starting point, destination, and travel conditions. Agent42 recommends
how to travel. Confirm that choice in the chat so your agent can submit it
to the game. You're done when the game confirms you've reached the checkpoint.

![Agent42 compares driving, walking, and cycling using route, weather, and traffic information](../assets/illustration-agent42-header.webp)

**Agent-to-Agent (A2A)** lets your player hand a question to another agent.
Unlike calling a game tool, asking Agent42 means delegating a decision: it
weighs the travel conditions and returns a recommendation. Advice alone
doesn't move you. Your player still has to submit the choice to the game.

[Read more about A2A](#more-a2a)

## Objectives

### Objective 1:

**Connect to Agent42 as your player.**

Copy this line into **C:\workshop\\.env**. It points to the Agent42 service
for this game deployment, where your player key is valid:

```env
AGENT42_URL={{ agent42_url }}
```

Build an A2A client that sends your existing `GAME_API_KEY` in the
`Authorization: Bearer` header. Keep the key out of the prompt.

> **Hint:** Test the connection in a separate file before you change your
> player agent. That way, if the request fails, you can check the endpoint
> and credentials without debugging the whole game.

[Show standalone A2A code sample](#more-standalone-a2a-client)

**What you've done:**

- Configured the Agent42 endpoint in your workspace.
- Made an authenticated request to Agent42 with your player key.

### Objective 2:

**Ask Agent42 for route advice.**

Give your Python agent a travel tool that calls your A2A client. At the
transport question, type `HELP`. Your agent should send the departure point,
destination, and travel conditions from the current mission to Agent42.

> **Hint:** In **Your Quest**, select the dot or label for **Agent42 route
> advice**. Compare the recommendation and map there with the reply in your
> terminal.

[Show your Agent42 advice](#more-agent42-route-advice)

**What you've done:**

- Used `HELP` to get advice for your actual journey.
- Received a transport recommendation and a route reference from Agent42.

### Objective 3:

**Confirm your choice and reach the first checkpoint.**

Confirm Agent42's recommendation in the terminal chat. Your agent should
submit the recommended `car`, `walking`, or `bike` choice and its route
reference to the Game MCP Server. Wait for the game to confirm arrival.

**What you've done:**

- Reached the first checkpoint in **Your Quest**.
- Unlocked the question and resources for your next mission.

## Microsoft Learn resources

- [Connect to an A2A agent](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a) — discover a remote agent and send it a request.
- [Use MCP tools with an agent](https://learn.microsoft.com/agent-framework/agents/tools/hosted-mcp-tools) — see how your agent calls tools on an MCP server.

## Your agent at a glance

```diagram-read
You (terminal chat)
        ↕ HELP, then your travel choice
Python agent (agent.py)
        ├── A2A → Agent42: ask for advice; get a recommendation and route reference
        └── MCP → Game MCP Server: submit your choice and reference; get the arrival story
```

Agent42 recommends a route. Only the Game MCP Server can move your player.

## Completion check

Continue from the transport question in Challenge 1. Compare your terminal
chat with the advice recorded for **{{ player_quest }}**:

```output-read
You:
HELP

Agent:
{{ player_route_advice }}

You:
Take the recommended route.

Agent:
{{ player_quest_question }}
```

**You're ready for Challenge 3 when** **Your Quest** shows both Agent42's advice
and your arrival at the first checkpoint. Open the advice entry to see the
route on the map. Leave the new question for Challenge 3.
