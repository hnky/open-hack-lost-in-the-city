---
name: common-knowledge
description: "Use when: editing workshop docs, README content, lab instructions, product names, setup steps, or terminology in this repository. Remembers common repository facts and preferred wording."
---

# Common Repository Knowledge

Use these facts when editing documentation, workshop steps, README content, or generated workshop materials.

## Product Names

- Use **Microsoft Foundry**.
- Do not write **Azure AI Foundry** or **Azure Foundry**.
- **Azure OpenAI** is still valid when referring to the model endpoint, deployment, or API key.
- **Azure AI Search** is valid when referring to the search service or knowledge base backing retrieval.
- **Microsoft Agent Framework**, **MCP**, and **A2A** are valid workshop terms.
- **Agent42** is the transport expert agent.
- **Lost in the City** is the workshop/game family name.

## Lab Environment

- The attendee works inside the Windows 11 lab VM.
- The workshop folder on the lab VM is **C:\workshop**.
- Tell attendees to open VS Code by clicking the **Visual Studio Code** icon on the Windows desktop.
- The **C:\workshop** folder should already be open in VS Code.
- The terminal should be PowerShell and should be inside **C:\workshop**.
- The **.env** file already exists in **C:\workshop**; attendees add values to it rather than creating a new one.
- The attendee copies the game-specific **GAME_MCP_URL** from the rendered instructions into **.env**.

## Workshop Writing Style

- Instructions are shared Markdown lessons rendered per game, not delivered through Skillable.
- Use bold text for plain folder names and paths in prose, for example **C:\workshop** and **C:\workshop\.env**.
- Avoid inline code for plain folder/path references in prose unless it is actual code, a command fragment, an environment variable name, a literal value, or an error message.
- Keep workshop step files simple: headings, paragraphs, ordered lists, unordered lists, and fenced code blocks.
- State the point directly. Don't write "This matters because…" or add "Why it matters" headings; say what matters.

## Per-Game Player Content

- Guided sources live in `player/guided/`; Challenge sources live in `player/challenge/`; the dashboard serves `/<slug>/player`.
- Game variables are documented in `player/README.md`. Use the allowlisted placeholders, never credentials or executable templates.
- Each game can have start/end datetimes, an IANA timezone, and a Player mode, edited in the game editor. The MCP server enforces the play window; outside it, the Player page hides lessons, navigation, registration, and city-guide downloads.
- Admin and dashboard container builds include the shared lessons and screenshots. Redeploy them after source edits; local development reads the source directly.
- `player/index.html` is an archived Guided Mode index, not the current delivery path. The legacy Skillable import and its generator have been removed. Edit the shared lesson sources for per-game content changes.

## Keep the Proctor Guide and Player Guide in Sync

- The proctor guide at `/philadelphia/proctor` (`src/services/game-server/proctor.py`, `templates/proctor.html`) describes the player experience for the person running the room. It must always match the player guide.
- Whenever you change Challenge lessons in `player/challenge/`, hint code samples, the reference agents in `agents/player/`, models or lab resources the lessons use, the quest content, the city guide, the player page behavior, or the event schedule, check the proctor guide in the same change and update it: the challenge cards (`CHALLENGES` in `proctor.py`), the extracted code snippets, the reference files, the models list, the links, the story and map, and the schedule.
- Likewise, when you change the proctor guide's description of a challenge, confirm the player lesson still says the same thing.
- Before finishing such a change, run `python -m unittest discover -s tests -p test_proctor.py` from `src/services/game-server`, and mention in your summary that the proctor guide was checked.
