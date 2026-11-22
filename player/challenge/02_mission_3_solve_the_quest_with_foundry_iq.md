# Challenge 3: Follow the City Guide Clue

Getting here took a route; getting further takes a fact. Once the game
reveals the checkpoint clue, it appears here:

**{{ player_quest_question }}**

Somewhere in the {{ game_city }} guide is a passage you can use as evidence.
Build a City Guide specialist with **Foundry IQ** to find it. The documents
are already in your lab's **city-guide** Blob Storage container.

![City guide documents are indexed into passages that the player can search](../assets/illustration-foundry-iq-indexing.webp)

**Foundry IQ** uses Azure AI Search to retrieve passages from those
documents. If your agent offers an answer, ask it to show you the passage
that supports it. Would you submit that answer based on the passage alone?

[Read more about Foundry IQ](#more-foundry-iq)

## Objectives

1. Inspect the question returned by the game MCP server.
2. Locate the provided **city-guide** container in your lab's storage account.
3. Create a Foundry IQ knowledge base using that Azure Blob Storage source.
4. Add the Foundry IQ knowledge base as a focused tool for the player agent.
5. Retrieve evidence that directly supports the current question.
6. Make the agent refuse to fabricate an answer when the document does not
   contain enough evidence.
7. Submit only the grounded answer to MCP and continue only after the game
   accepts it.

## Rules

- The supplied documents are the authority for the question.
- Keep Foundry credentials and connection details in **C:\workshop\\.env**.
- Do not embed the expected answer in source code or agent instructions.
- Keep retrieved evidence separate from the private Player API key.
- Surface retrieval and grounding failures instead of returning a
  success-shaped guess.

## Completion check

The player uses Foundry IQ to retrieve supporting evidence, submits a grounded
answer, and MCP confirms that the question is solved. Read the scene it
reveals before setting off again.
