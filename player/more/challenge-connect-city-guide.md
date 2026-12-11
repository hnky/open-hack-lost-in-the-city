# Connect your agent to the City Guide

1. **Get the connection details.** In Microsoft Foundry, open the knowledge base you tested. Copy its name, Azure AI Search endpoint, and Search API key into your existing **C:\workshop\\.env** file. Use the Search key for this connection, not your game key.
2. **Add the guide alongside the game.** Keep your game connection. For the second MCP connection, **api-key** is the header that carries your Azure AI Search key. **knowledge_base_retrieve** is the tool your agent calls to find a passage.

   After your Python agent loads **.env**, prepare the City Guide connection settings:

   ```python
   import os

   endpoint = os.environ["AZURE_SEARCH_ENDPOINT"].rstrip("/")
   name = os.environ["AZURE_SEARCH_KNOWLEDGE_BASE_NAME"]
   url = f"{endpoint}/knowledgebases/{name}/mcp?api-version=2026-08-01-preview"

   headers = {"api-key": os.environ["AZURE_SEARCH_KEY"]}
   allowed_tools = ["knowledge_base_retrieve"]
   ```

   Connect to **url** using **headers**. Pass **allowed_tools** to the City Guide MCP tool so your agent can search the guide. The key stays in the connection, not in your chat prompt.

3. **Try it in your terminal chat.** Ask: “{{ player_quest_question }} Show me the passage from the City Guide that supports your answer. Don't submit it yet.” Check the passage the agent returns.
