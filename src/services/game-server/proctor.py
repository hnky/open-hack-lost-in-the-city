"""Read-only per-game facilitator briefing. No player or admin credentials are used."""
import hashlib
import hmac
import math
import os
import re
import secrets
import time
from urllib.parse import parse_qs, urlencode
from urllib.request import urlopen

from markdown_it import MarkdownIt
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import RedirectResponse, Response

import storage
from admin_auth import SESSION_SECONDS, verify_password
from workshop_instructions import BASE_DIR, CHALLENGE_DIR, MORE_DIR, MORE_LINK, TEMPLATES, public_url

STEPS = 4
ENV_ADDED = {
    1: ("GAME_MCP_URL", "GAME_API_KEY"),
    2: ("AGENT42_URL",),
    3: ("AZURE_SEARCH_ENDPOINT", "AZURE_SEARCH_KNOWLEDGE_BASE_NAME", "AZURE_SEARCH_KEY"),
}
ENV_BASE = (
    ("AZURE_OPENAI_ENDPOINT", "https://<their-foundry-resource>.openai.azure.com/openai/v1"),
    ("AZURE_OPENAI_API_KEY", "<their Foundry key>"),
    ("AZURE_OPENAI_DEPLOYMENT_NAME", "<their model deployment name>"),
)


def _env_files(links: dict[str, str]) -> list[list[tuple[str, bool]]]:
    """The whole .env after each challenge; lines new in that challenge are flagged."""
    values = {
        "GAME_MCP_URL": links["mcp"],
        "GAME_API_KEY": "<their player key, shown on their player page>",
        "AGENT42_URL": links["agent42"],
        "AZURE_SEARCH_ENDPOINT": "https://<their-search-service>.search.windows.net",
        "AZURE_SEARCH_KNOWLEDGE_BASE_NAME": "<their knowledge base name>",
        "AZURE_SEARCH_KEY": "<their search admin key>",
    }
    files = []
    for step in range(1, STEPS + 1):
        lines = [(f"{name}={value}", False) for name, value in ENV_BASE]
        for number in range(1, step + 1):
            lines += [(f"{name}={values[name]}", number == step and step > 1) for name in ENV_ADDED.get(number, ())]
        files.append(lines)
    return files


HEADERS = {
    "Cache-Control": "private, no-store",
    "Vary": "Cookie",
    "Referrer-Policy": "same-origin",
    "X-Robots-Tag": "noindex, nofollow",
    "Content-Security-Policy": "default-src 'none'; img-src 'self'; style-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
}


def _guide(slug: str) -> str:
    return f"/{slug}/proctor"


def _cookie(slug: str) -> str:
    return f"{slug.replace('-', '_')}_proctor_session"


def _credential(slug: str) -> str | None:
    return storage.proctor_password_hash(slug) or os.getenv("PROCTOR_PASSWORD")

CHALLENGES = (
    {
        "title": "Pick up the trail", "skill": "Agent harness + MCP",
        "idea": "An agent is a model plus a loop plus tools. Players build the loop, then give it the game's tools over MCP.",
        "does": ["Build a chat loop with Microsoft Agent Framework against the model in their Foundry project.",
                 "Connect to the Game MCP Server with their own player key and load its game prompt.",
                 "Type START and let the agent tell their assigned quest's opening and first mission."],
        "done": "The agent tells the real opening and first mission, then stops at the transport question. Your Quest shows the same story.",
        "stuck": ["The agent invents a location: the MCP connection or game prompt isn't loaded, so it is improvising.",
                  "401 from the game: the key in .env isn't the one on the player page.",
                  "Model errors: endpoint, key or deployment name copied wrongly from Microsoft Foundry."],
        "ask": "Where did your agent get that location from?",
    },
    {
        "title": "Find a route with Agent42", "skill": "A2A",
        "idea": "Agent42 is a separate agent hosted for the event. The player's agent delegates the transport question to it instead of guessing.",
        "does": ["Call Agent42 from a small standalone A2A script first, to see the protocol working on its own.",
                 "Type HELP so their agent sends Agent42 the origin, destination and conditions of this leg.",
                 "Confirm the advice, so the agent submits the transport mode and route reference to the game."],
        "done": "Your Quest shows Agent42's advice and the confirmed route, and the game has accepted the first checkpoint.",
        "stuck": ["Agent42 takes a while: it checks weather, traffic and routes. The timeout is 60 seconds.",
                  "The agent submits a mode but no route reference.",
                  "The agent invents conditions instead of asking Agent42."],
        "ask": "Agent42 recommends. Who confirms the choice actually counted?",
    },
    {
        "title": "Follow the city guide clue", "skill": "Foundry IQ",
        "idea": "Instead of trusting the model's memory, the agent retrieves evidence from the event's city guide and answers from that.",
        "does": ["Download the city guide ZIP from the player page, extract it, and upload the Markdown files to a private city-guide container in the lab's storage account.",
                 "Create a Foundry IQ knowledge base on that container, and test it in a Foundry agent.",
                 "Connect their Python agent to the knowledge base over MCP and answer the clue."],
        "done": "The agent answers from a retrieved passage, the game accepts it, and the next scene unlocks.",
        "stuck": ["Uploaded the ZIP instead of the extracted .md files.",
                  "Asked questions before indexing finished.",
                  "Used the game key in the api-key header: that header takes the Azure AI Search key.",
                  "The answer is right but ungrounded. Ask for the passage that supports it."],
        "ask": "Which passage supports that answer?",
    },
    {
        "title": "Reach the door and read the note", "skill": "Custom tool + structured output",
        "idea": "A custom tool is a Python function the agent can call. Structured output forces the model inside it to return named fields instead of prose.",
        "does": ["Get fresh Agent42 advice for the last leg, not the one from challenge 2.",
                 "Write read_secret_note: a tool that sends the note image to the deployed multimodal model and returns language, translation and password.",
                 "Show the translation in chat and submit only the password."],
        "done": "The game accepts the password and the door opens. The server reports the quest complete.",
        "stuck": ["Reusing the previous route reference.",
                  "The agent guesses a password when the image is unclear. A null password is the correct result.",
                  "Trying to deploy a separate vision model. The existing deployment is multimodal."],
        "ask": "What does the model return, and which field goes to the game?",
    },
    {
        "title": "Recap your player agent", "skill": "The whole picture",
        "idea": "A thank-you and a recap. Nothing to build.",
        "does": ["Read the five-card recap: harness, MCP, A2A, Foundry IQ, custom tool.",
                 "Follow the Learn links for whatever they want to go deeper on."],
        "done": "They can name which part of their agent does what.",
        "stuck": [],
        "ask": "Which of the five would you reuse first at work?",
    },
)


def _short(address):
    return address.split(",")[0]


def _km(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def _route(quest):
    """Steps for the timeline plus a to-scale map built from the quest's real coordinates."""
    steps, stops = [], []
    for m in quest.get("missions", []):
        if m.get("type") == "move":
            a = (m["start_lat"], m["start_lng"])
            b = (m["end_lat"], m["end_lng"])
            for name, point in ((_short(m["start_address"]), a), (_short(m["end_address"]), b)):
                if not stops or stops[-1]["name"] != name:
                    stops.append({"name": name, "lat": point[0], "lng": point[1]})
            steps.append({"kind": "move", "start": _short(m["start_address"]), "end": _short(m["end_address"]),
                          "km": round(_km(a, b), 1), "prompt": m.get("arrival_prompt"), "done": m.get("complete_prompt")})
        else:
            kind = "note" if m.get("image_url") else "clue"
            steps.append({"kind": kind, "mission": m.get("mission"), "prompt": m.get("arrival_prompt"),
                          "answers": m.get("valid_answers") or [], "done": m.get("complete_prompt"),
                          "image": m.get("image_url") if str(m.get("image_url", "")).startswith("/player-assets/") else None})
    if len(stops) > 1:
        lat0 = sum(s["lat"] for s in stops) / len(stops)
        scale = math.cos(math.radians(lat0))
        xs = [s["lng"] * scale for s in stops]
        ys = [-s["lat"] for s in stops]
        span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1
        for s, x, y in zip(stops, xs, ys):
            s["x"] = round(40 + (x - min(xs)) / span * 520, 1)
            s["y"] = round(40 + (y - min(ys)) / span * 520, 1)
    height = round(max((s["y"] for s in stops if "y" in s), default=0) + 50)
    return {"steps": steps, "stops": stops, "height": max(height, 140), "total_km": round(sum(s["km"] for s in steps if s["kind"] == "move"), 1)}


def _chapter_images() -> list[str | None]:
    images = []
    for path in sorted(CHALLENGE_DIR.glob("[0-9][0-9]_*.md")):
        image = re.search(r"!\[[^\]]*\]\(\.\./assets/([\w.-]+)\)", path.read_text(encoding="utf-8"))
        images.append(f"/player-assets/{image[1]}" if image else None)
    return images


def _agent_listings(directory) -> list[list[tuple[str, bool]]]:
    """Each challenge's full agent.py, with the lines it adds to the previous one flagged."""
    listings, previous = [], set()
    for number in range(1, STEPS + 1):
        lines = (directory / f"agent_{number}.py").read_text(encoding="utf-8").splitlines()
        listings.append([(line, line not in previous and bool(line.strip())) for line in lines])
        previous = set(lines)
    return listings


def _login_screen(request, *, error="", status=200):
    slug = request.path_params["slug"]
    game = storage.get_game(slug) or {}
    return TEMPLATES.TemplateResponse(request, "proctor_login.html", {
        "error": error, "enabled": status != 503, "slug": slug,
        "city": game.get("display_name") or slug},
                                      status_code=status, headers=HEADERS)


def _session_key(token, credential):
    # Rotation changes the lookup key, immediately invalidating existing sessions.
    return hmac.new(credential.encode(), token.encode(), hashlib.sha256).hexdigest()


async def proctor_submit(request: Request) -> Response:
    slug = request.path_params["slug"]
    if await run_in_threadpool(storage.get_game, slug) is None:
        return Response("Event not found.", status_code=404, headers=HEADERS)
    guide, cookie = _guide(slug), _cookie(slug)
    secure = request.url.hostname not in {"localhost", "127.0.0.1", "::1"} or request.url.scheme == "https"
    expected_origin = f"{'https' if secure else 'http'}://{request.url.netloc}"
    if request.headers.get("origin") != expected_origin:
        return Response("Same-origin form submission required.", status_code=403, headers=HEADERS)
    if request.url.path.endswith("/logout"):
        response = RedirectResponse(guide, status_code=303, headers=HEADERS)
        token = request.cookies.get(cookie, "")
        credential = await run_in_threadpool(_credential, slug)
        if credential and len(token) == 43:
            await run_in_threadpool(storage.delete_proctor_session, slug, _session_key(token, credential))
        response.delete_cookie(cookie, path=guide, secure=secure, httponly=True, samesite="strict")
        return response
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > 4096:
            return Response(status_code=413, headers=HEADERS)
        data.extend(chunk)
    password = parse_qs(data.decode("utf-8", errors="replace")).get("password", [""])[0]
    verifier = await run_in_threadpool(storage.proctor_password_hash, slug)
    bootstrap = os.getenv("PROCTOR_PASSWORD", "")
    if not (verifier or bootstrap):
        return _login_screen(request, status=503)
    valid = False
    if password:
        if verifier:
            valid = len(password) <= 128 and await run_in_threadpool(verify_password, password, verifier)
        else:
            valid = secrets.compare_digest(password.encode(), bootstrap.encode())
    if not valid:
        return _login_screen(request, error="That password didn't match. Try again.", status=401)
    token = secrets.token_urlsafe(32)
    await run_in_threadpool(storage.create_proctor_session, slug, _session_key(token, verifier or bootstrap),
                            int(time.time()) + SESSION_SECONDS)
    response = RedirectResponse(guide, status_code=303, headers=HEADERS)
    response.set_cookie(cookie, token, max_age=SESSION_SECONDS, path=guide, secure=secure,
                        httponly=True, samesite="strict")
    return response


MAP_API = "https://atlas.microsoft.com/map/static"
_map_cache: dict[str, bytes] = {}


def _signed_in(request: Request, slug: str) -> bool:
    credential = _credential(slug)
    token = request.cookies.get(_cookie(slug), "")
    return bool(credential) and len(token) == 43 and storage.proctor_session_expiry(slug, _session_key(token, credential)) > time.time()


def _mercator_y(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def _frame(stops, width, height, margin=.8):
    """Centre and the largest whole zoom at which every stop fits inside the image."""
    lngs, lats = [s["lng"] for s in stops], [s["lat"] for s in stops]
    ys = [_mercator_y(lat) for lat in lats]
    lng_span = max(max(lngs) - min(lngs), 1e-6)
    y_span = max(max(ys) - min(ys), 1e-9)
    zoom = 20
    while zoom > 0:
        pixels = 512 * 2 ** zoom
        if lng_span / 360 * pixels <= width * margin and y_span / (2 * math.pi) * pixels <= height * margin:
            break
        zoom -= 1
    centre_y = (max(ys) + min(ys)) / 2
    centre_lat = math.degrees(2 * math.atan(math.exp(centre_y)) - math.pi / 2)
    return (max(lngs) + min(lngs)) / 2, centre_lat, zoom


def _fetch_map(stops, key):
    width, height = 1200, 800
    lng, lat, zoom = _frame(stops, width, height)
    path = "lc20221B|lw4||" + "|".join(f"{s['lng']} {s['lat']}" for s in stops)
    pins = "default|coC8431B|lc000000|ls16||" + "|".join(
        f"'{i}'{s['lng']} {s['lat']}" for i, s in enumerate(stops, 1))
    query = urlencode({"api-version": "2024-04-01", "tilesetId": "microsoft.base.road", "zoom": zoom,
                       "center": f"{lng},{lat}", "width": width, "height": height, "path": path, "pins": pins,
                       "subscription-key": key})
    with urlopen(f"{MAP_API}?{query}", timeout=15) as response:
        return response.read()


def proctor_map(request: Request) -> Response:
    slug = request.path_params["slug"]
    if storage.get_game(slug) is None or not _signed_in(request, slug):
        return Response("Sign in required.", status_code=401, headers=HEADERS)
    key = os.getenv("AZURE_MAPS_KEY", "")
    version, doc = storage.load_published(slug)
    try:
        quest = (doc.get("quests") or [])[int(request.query_params.get("quest", "0"))]
    except (ValueError, IndexError):
        return Response("Unknown quest.", status_code=404, headers=HEADERS)
    stops = _route(quest)["stops"]
    if not key or len(stops) < 2:
        return Response("No map available.", status_code=404, headers=HEADERS)
    cache_key = repr((slug, version, [(s["name"], s["lat"], s["lng"]) for s in stops]))
    if cache_key not in _map_cache:
        try:
            _map_cache[cache_key] = _fetch_map(stops, key)
        except Exception:
            return Response("Map service unavailable.", status_code=502, headers=HEADERS)
    return Response(_map_cache[cache_key], media_type="image/png", headers=HEADERS)


def proctor_guide(request: Request) -> Response:
    slug = request.path_params["slug"]
    game = storage.get_game(slug)
    if not game:
        return Response("Event not found.", status_code=404, headers=HEADERS)
    if not _credential(slug):
        return _login_screen(request, status=503)
    if not _signed_in(request, slug):
        return _login_screen(request)

    version, doc = storage.load_published(slug)
    quests = doc.get("quests") or []
    steps = BASE_DIR / "player-reference" / "steps"
    if not steps.is_dir():
        steps = BASE_DIR.parents[1] / "agents" / "player" / "steps"
    game_server = public_url("GAME_SERVER_URL", "http://localhost:8000")
    mcp = f"{game_server}/{slug}/mcp"
    agent42_base = public_url("AGENT42_URL", "http://localhost:8042")
    agent42 = agent42_base + "/"
    scheme = request.headers.get("x-forwarded-proto", request.url.scheme).split(",")[0].strip()
    dashboard = f"{scheme}://{request.url.netloc}"
    links = {"player": f"{dashboard}/{slug}/player", "dashboard": f"{dashboard}/{slug}/dashboard",
             "mcp": mcp, "agent42": agent42, "agent42_card": f"{agent42_base}/.well-known/agent-card.json"}
    images, listings = _chapter_images(), _agent_listings(steps)
    requirements = (steps.parent / "requirements.txt").read_text(encoding="utf-8").strip().splitlines()
    # The fifth challenge recaps the finished agent.
    env_files = _env_files(links)
    code = [{"code": listings[min(i, STEPS - 1)], "step": min(i, STEPS - 1) + 1, "env": env_files[min(i, STEPS - 1)], "mark": 0 < i < STEPS,
             "image": images[i] if i < len(images) else None} for i in range(len(CHALLENGES))]
    return TEMPLATES.TemplateResponse(request, "proctor.html", {
        "game": game, "version": version, "doc": doc, "code": code, "requirements": requirements,
        "links": links, "has_map": bool(os.getenv("AZURE_MAPS_KEY")), "routes": [(q, _route(q)) for q in quests], "challenges": CHALLENGES,
    }, headers=HEADERS)
