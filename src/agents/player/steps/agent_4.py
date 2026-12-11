"""Challenge 4: the agent also reads the note with a custom tool that returns structured output."""

import asyncio
import mimetypes
import os
from pathlib import Path
from typing import Annotated
from urllib.parse import urlsplit

import httpx
from agent_framework import Agent, Content, MCPStreamableHTTPTool, Message, tool
from agent_framework.a2a import A2AAgent
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv
from pydantic import BaseModel, Field

GREEN = "\033[32m"
PURPLE = "\033[35m"
RESET = "\033[0m"


class SecretNote(BaseModel):
    """The shape the model must answer in."""

    language: str = Field(description="The language the note is written in.")
    translation: str = Field(description="The full note translated to English.")
    password: str = Field(description="The secret password, exactly as written on the note.")


async def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"), override=True)

    # The model the agent reasons with.
    client = OpenAIChatClient(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/").removesuffix("/openai/v1"),
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        model=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"],
    )

    # The game: its tools and its instructions come over MCP, with your player key.
    game_mcp = MCPStreamableHTTPTool(
        name="Gaming MCP Server",
        url=os.environ["GAME_MCP_URL"],
        static_headers={"Authorization": f"Bearer {os.environ['GAME_API_KEY']}"},
    )

    # The city guide: a Foundry IQ knowledge base, reached over MCP with the search key.
    city_guide = MCPStreamableHTTPTool(
        name="City Guide Knowledge Base",
        url=(
            f"{os.environ['AZURE_SEARCH_ENDPOINT'].rstrip('/')}/knowledgebases/"
            f"{os.environ['AZURE_SEARCH_KNOWLEDGE_BASE_NAME']}/mcp?api-version=2026-08-01-preview"
        ),
        static_headers={"api-key": os.environ["AZURE_SEARCH_KEY"]},
        allowed_tools=["knowledge_base_retrieve"],
        load_prompts=False,
    )

    # Agent42 is another agent, reached over A2A with the same player key.
    agent42 = A2AAgent(
        name="Agent42",
        description="Transport expert: recommends walking, biking or a car for a trip, with a route map.",
        url=os.environ["AGENT42_URL"],
        http_client=httpx.AsyncClient(
            headers={"Authorization": f"Bearer {os.environ['GAME_API_KEY']}"},
            timeout=httpx.Timeout(60.0, connect=10.0),
        ),
    )

    async with client.client, game_mcp, agent42, city_guide:
        game_play_prompt = await game_mcp.get_prompt("game_play_prompt")

        # A second agent that only reads notes. It answers with a SecretNote.
        note_reader = Agent(
            client=client,
            name="Note Reader",
            instructions=(
                "You read photos of handwritten notes. Detect the language, translate the whole "
                "note to English, and find the secret password exactly as it is written."
            ),
        )

        # The custom tool: the game agent calls it with the image URL the game gives it.
        @tool(
            name="read_secret_note",
            description="Read the note image the game gives you. Returns the language, an English translation and the secret password.",
        )
        async def read_secret_note(
            image_url: Annotated[str, Field(description="The URL of the note image from the game.")],
        ) -> SecretNote:
            message = Message("user", [
                Content.from_text("Read this note."),
                Content.from_uri(image_url, media_type=mimetypes.guess_type(urlsplit(image_url).path)[0] or "image/png"),
            ])
            response = await note_reader.run(message, options={"response_format": SecretNote})
            return response.value

        # Hand Agent42 to the game agent as a tool it can call.
        ask_agent42 = agent42.as_tool(
            name="ask_agent42",
            description=(
                "Ask Agent42 for the best way to get from one place to another. "
                "Pass a full natural-language question including origin and destination."
            ),
            arg_name="question",
            arg_description="The transport question to send to Agent42.",
        )

        agent = Agent(
            client=client,
            name="Game Play Agent",
            instructions=game_play_prompt,
            tools=[game_mcp, ask_agent42, city_guide, read_secret_note],
        )

        print("Chat with Game Play Agent (type 'exit' or 'quit' to stop)\n")
        session = agent.create_session()
        response = await agent.run("start the game", session=session)
        print(f"{PURPLE}Agent:{RESET} {response.text}\n")

        while True:
            try:
                user_input = input(f"{GREEN}You:{RESET} ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit"}:
                break
            response = await agent.run(user_input, session=session)
            print(f"{PURPLE}Agent:{RESET} {response.text}\n")


if __name__ == "__main__":
    asyncio.run(main())
