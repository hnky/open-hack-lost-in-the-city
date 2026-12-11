"""Public /start page: the events attendees pick from first in the lab."""
from __future__ import annotations

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import Response

import storage
from game_schedule import game_availability
from workshop_instructions import TEMPLATES

HEADERS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
           "Content-Security-Policy": "default-src 'none'; img-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'"}


def _events() -> list[dict]:
    events = []
    for game in storage.list_games():
        mode = "challenge" if game.get("player_mode") == "challenge" else "guided"
        availability = game_availability(game)
        if availability["state"] == "ended":
            continue
        events.append({"game": game, "mode": mode, "open": availability["state"] == "open",
                       "message": availability["message"]})
    return events


async def start_page(request: Request) -> Response:
    events = await run_in_threadpool(_events)
    return TEMPLATES.TemplateResponse(request, "start.html", {"events": events}, headers=HEADERS)
