# Challenge 5: Recap Your Player Agent

You built a player agent for **{{ player_quest }}**. Nothing new to set up:
this is a look back at what each part did.

## Objectives

Look back at the five pieces that helped your agent play the game.

## Your agent at a glance

1. **Agent harness**

   The code around the model kept your chat session alive. When you replied
   “Yes,” the agent still knew which question you were answering.

   [Explore the agent harness](https://learn.microsoft.com/agent-framework/get-started/harness)

2. **Model Context Protocol (MCP)**

   Your agent used MCP to call the game's tools. The Game MCP Server
   accepted your move and recorded your arrival; the model didn't decide that you'd arrived.

   [Use MCP tools](https://learn.microsoft.com/agent-framework/agents/tools/hosted-mcp-tools)

3. **Agent-to-Agent (A2A)**

   When you typed **HELP**, your agent asked Agent42 how to travel.
   Agent42 recommended a route. You chose whether to take it.

   [Connect to an A2A agent](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

4. **Foundry IQ**

   Your checkpoint question: **{{ player_quest_question }}**

   The City Guide retrieved a passage from your knowledge base. That passage
   gave your agent evidence for the answer it submitted to the game.

   [How knowledge retrieval works](https://learn.microsoft.com/azure/search/agentic-retrieval-overview)

5. **Custom tool**

   The Note Reader takes a note image and returns its language, translation,
   and password as separate fields. Your agent can show the translation
   and submit just the password. A quest without a note doesn't need this tool.

   [Build a function tool](https://learn.microsoft.com/agent-framework/get-started/add-tools) · [Return structured output](https://learn.microsoft.com/azure/ai-services/openai/how-to/structured-outputs)

## Thanks for playing!

Thanks for exploring {{ game_city }} with us, **{{ player_name }}**.
You started with a chat loop and built an agent that could ask for directions,
follow a clue, and find its way through the city. See you on the next quest!
