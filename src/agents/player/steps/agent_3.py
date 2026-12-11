"""Challenge 3: the agent also searches the city guide in Foundry IQ."""

import asyncio
import os
from pathlib import Path

import httpx
from agent_framework import Agent, MCPStreamableHTTPTool
from agent_framework.a2a import A2AAgent
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv

GREEN = "\033[32m"
PURPLE = "\033[35m"
RESET = "\033[0m"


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
            tools=[game_mcp, ask_agent42, city_guide],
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
