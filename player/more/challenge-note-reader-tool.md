# Build the Note Reader tool

Use the vision-capable chat client from your player agent. **SecretNote**
defines the result; **@tool** makes the Python function callable by your agent.

```python
import mimetypes
from urllib.parse import urlsplit

from agent_framework import Agent, Content, Message, tool
from pydantic import BaseModel


class SecretNote(BaseModel):
    language: str
    translation: str
    password: str | None


def build_note_reader_tool(client):
    reader = Agent(client=client, name="Note Reader")

    @tool
    async def read_secret_note(image_url: str) -> SecretNote:
        """Read the note image supplied by the game."""
        media_type = mimetypes.guess_type(urlsplit(image_url).path)[0] or "image/png"
        message = Message("user", [
            Content.from_text(
                "Identify the language, translate the note into English, and copy "
                "the password exactly. If you cannot read it, return null for password."
            ),
            Content.from_uri(image_url, media_type=media_type),
        ])
        response = await reader.run(message, options={"response_format": SecretNote})
        if not isinstance(response.value, SecretNote):
            raise ValueError("The Note Reader did not return a structured result.")
        return response.value

    return read_secret_note
```

When you create your player agent, add **build_note_reader_tool(client)** to
its existing tools alongside the game, Agent42, and City Guide connections.
When the game provides a note image, the agent passes that URL to the tool.
Show **translation** in chat. Submit **password** only if the tool could read it.
