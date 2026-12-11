# Challenge 3: Follow the City Guide Clue

Challenge 2 brought you to the first checkpoint. Before you can travel
again, your agent needs to answer a question about {{ game_city }}. Here's
the question from your current quest:

**{{ player_quest_question }}**

Connect your agent to the City Guide with **Foundry IQ**. Ask it to find
the passage that answers the question, show you the evidence, and submit
the answer to the game.

![City guide documents are indexed into passages that the player can search](../assets/illustration-foundry-iq-indexing.webp)

**Foundry IQ** uses Azure AI Search to retrieve passages from those
documents. If your agent offers an answer, ask it to show you the passage
that supports it. Would you submit that answer based on the passage alone?

[Read more about Foundry IQ](#more-foundry-iq)

## Objectives

### Objective 1:

**Make the city guide searchable.**

The guide isn't uploaded yet. Download the guide for your game, upload the
extracted documents to Azure Blob Storage, and use them to create your
Foundry IQ knowledge base. Before connecting your Python agent, test the
knowledge base in a Microsoft Foundry agent using your checkpoint question.

{{ player_guide_zip }}

[Show download and setup steps](#more-challenge-city-guide-setup)

> **Hint:** Read the returned passage. Does it state the fact you need, or
> does it just mention the right landmark?

**What you've done:**

- Connected the supplied city guide documents to a knowledge base.
- Found a passage that answers your checkpoint question.

### Objective 2:

**Give your Python agent access to the City Guide.**

In Challenge 1 you connected your agent to the game. Now add a second MCP
connection, this time to the knowledge base you tested in Objective 1.
The game connection submits answers. The City Guide connection looks them up.

> **Hint:** Ask for the passage before asking for an answer. If retrieval
> fails or the passage doesn't answer the question, your agent should say
> so and leave the game state unchanged.

[How do I connect my agent to the guide?](#more-challenge-connect-city-guide)

**What you've done:**

- Called the City Guide from your terminal chat.
- Seen the passage your agent used rather than relying on its memory.

### Objective 3:

**Solve the clue and unlock the next scene.**

Compare the proposed answer with the passage. If the text supports it,
ask your agent to submit just the answer to the Game MCP Server. Wait for
the game to accept it before setting off again.

**What you've done:**

- Answered your assigned question using evidence from the city guide.
- Received the game's confirmation and the next scene of your quest.

## Microsoft Learn resources

- [Agentic retrieval in Azure AI Search](https://learn.microsoft.com/azure/search/agentic-retrieval-overview) — see how a knowledge base retrieves evidence from documents.
- [Create a knowledge base](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-create-knowledge-base) — connect knowledge sources and configure retrieval.

## Your agent at a glance

```diagram-read
You (terminal chat)
        ↕ checkpoint question, passage, and answer
Python agent (agent.py)
        ├── A2A → Agent42 → route advice for travel missions
        ├── City Guide MCP → Foundry IQ → indexed city guide passages
        └── Game MCP Server → checks the answer and reveals the next scene
```

## Completion check

Continue the chat from Challenge 2. Ask about the same checkpoint question:

```output-read
You:
{{ player_quest_question }}
Look this up in the City Guide and show me the supporting passage before you submit anything.
```

Read the passage your agent returns in the terminal. If it supports the
answer, type `Submit that answer.` Open **Story so far** in **Your Quest**
to see the scene the game recorded after accepting it.

**You're ready for Challenge 4 when** the game accepts your answer and
reveals the next mission. A correct-looking answer in chat isn't enough.
