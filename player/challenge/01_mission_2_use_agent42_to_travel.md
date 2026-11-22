# Challenge 2: Find a Route with Agent42

Your first lead in **{{ player_quest }}** is somewhere else in {{ game_city }}.
Ask your player to read back the departure point, destination, and travel
conditions from its current mission. Which way should you go? Give the
decision to **Agent42**, the transport specialist, and follow the recommended
route until the game tells you what you find there.

![Agent42 compares driving, walking, and cycling using route, weather, and traffic information](../assets/illustration-agent42-header.webp)

**Agent-to-Agent (A2A)** lets your player hand a question to another agent.
Unlike calling a game tool, asking Agent42 means delegating a decision: it
weighs the travel conditions and returns a recommendation. Advice alone
doesn't move you. Your player still has to submit the choice to the game.

[Read more about A2A](#more-a2a)

## Specialist endpoint

Add the shared Agent42 endpoint to **C:\workshop\\.env**:

```env
AGENT42_URL={{ agent42_url }}
```

## Objectives

1. Build an authenticated A2A client for Agent42.
2. Send the same `GAME_API_KEY` as an `Authorization: Bearer` header.
3. Expose Agent42 to the main player as a focused travel tool.
4. Give Agent42 the complete origin, destination, and travel situation returned
   by the game MCP server.
5. Use Agent42's supported `car`, `walking`, or `bike` recommendation and route
   reference when submitting the movement answer to MCP.
6. Continue until the game confirms arrival at the first checkpoint and reveals
   the question and resources for the next mission.

## Rules

- Never place the Player API key in the A2A prompt or model context.
- Do not hard-code a transport answer.
- Do not claim arrival until MCP accepts the movement answer.
- Preserve Agent42 failures and timeouts as actionable errors.

## Completion check

Agent42 returns a defensible route recommendation, the agent submits it to MCP,
and the **Your Quest** sidebar on the right shows both the Agent42 advice and
arrival at the first checkpoint. Click the advice entry's dot or label to see
the route details and map.
