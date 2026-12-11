# Challenge 4: Reach the Door and Read the Note

A **custom tool** is a function you write and give your agent to call. In
this challenge, you'll build a Note Reader that takes an image of a note.
Inside the tool, a vision model reads the image and uses **structured output**
to return three named fields: **language**, **translation**, and **password**.
Your agent can show you the translation and send just the password to the game.

![The Note Reader turns an image into three fields: language, translation, and password](../assets/illustration-note-reader-header.png)

[What is a custom tool?](#more-custom-tool)

[What is structured output?](#more-structured-output)

## Objectives

### Objective 1:

**Reach the destination in your current mission.**

Resume your quest with the same player key. At the transport question, type
`HELP`. Your agent should send Agent42 the origin, destination, and travel
conditions for **this** leg. Review the advice and confirm your choice so
your agent can submit the transport mode and route reference to the game.

> **Hint:** Don't reuse the route reference from Challenge 2. Open the newest
> **Agent42 route advice** entry in **Your Quest** and check the destination.

**What you've done:**

- Used Agent42 to plan the remaining journey.
- Received the game's arrival scene and checked whether another task remains.

### Objective 2:

**Build the Note Reader tool and use it to read the note.**

If the game already reports that your quest is complete, skip to Objective 3.
Write a function called **read_secret_note** that takes the note image URL.
Have it ask a vision model for the three fields above. Register the function
as a tool on your player agent, then ask the agent to read the image from
the game's reply. Show the translation in chat, but submit only the password
to the Game MCP Server. If the text is unreadable, don't guess.

> **Hint:** Reuse the **gpt-5.6-luna** model already deployed for your player
> agent. It's multimodal: it can read the note image and your text instructions
> together. You don't need to deploy a separate vision model.

[Show Python sample: build the Note Reader tool](#more-challenge-note-reader-tool)

**What you've done:**

- Read the message in the note.
- Submitted the password and received the game's confirmation.

### Objective 3:

**Verify that your quest is complete.**

Ask your agent to check your status with the Game MCP Server. A completed
travel step is not necessarily a completed quest. If a mission is still
open, follow its instructions and check again.

**What you've done:**

- Confirmed that the server marks **{{ player_quest }}** complete.
- Found the ending in **Your Quest → Quest started → Story so far**.

## Microsoft Learn resources

- [Use vision-enabled chat models](https://learn.microsoft.com/azure/ai-services/openai/how-to/gpt-with-vision) — send an image with a question about its contents.
- [Use structured outputs](https://learn.microsoft.com/azure/ai-services/openai/how-to/structured-outputs) — specify the fields a model must return.

## Your agent at a glance

```diagram-read
You (terminal chat)
        ↕ travel choice, translation if needed, quest status
Python agent (agent.py)
        ├── A2A → Agent42: recommend a route for this leg
        ├── MCP → City Guide: look up facts, not passwords
        ├── Note Reader → vision model: read the supplied image, if any
        └── MCP → Game MCP Server: verify the answer and confirm completion
```

## Completion check

After the last mission, ask in the same conversation:

```output-read
You:
Check my quest status with the game server. Is there anything left to do?
If I've finished, read me the ending the game recorded.
```

**You're ready for Challenge 5 when** the server reports completion and the
ending in your terminal matches **Story so far**. If Competitive Mode is
enabled, look for **{{ player_name }}** on the **{{ game_name }}** leaderboard.
