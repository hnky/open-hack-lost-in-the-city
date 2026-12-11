import unittest
from unittest.mock import patch

from starlette.testclient import TestClient

import dashboard
import start


def game(slug, mode, **extra):
    return {"slug": slug, "display_name": f"Lost in {slug.title()}", "event_name": "Open Hack", "player_mode": mode,
            "starts_at": "", "ends_at": "", "timezone": "UTC", **extra}


class StartPageTests(unittest.TestCase):
    def test_lists_every_event_without_challenge_list(self):
        games = [game("philadelphia", "challenge"), game("san-francisco", "guided")]
        with patch.object(start.storage, "list_games", return_value=games):
            response = TestClient(dashboard.build_app()).get("/start")
        self.assertEqual(response.status_code, 200)
        for text in ("Lost in Philadelphia", "Lost in San-Francisco", "Challenge Mode", "Guided Mode",
                     "/philadelphia/player", "/san-francisco/player"):
            self.assertIn(text, response.text)
        self.assertNotIn("Pick Up the Trail", response.text)
        self.assertNotIn("Carillon", response.text)

    def test_closed_event_shows_message(self):
        closed = game("philadelphia", "challenge", starts_at="2099-01-01T10:00", ends_at="2099-01-01T16:00")
        with patch.object(start.storage, "list_games", return_value=[closed]):
            text = TestClient(dashboard.build_app()).get("/start").text
        self.assertIn("has not started", text)
        self.assertIn("Open the player page", text)

    def test_ended_event_is_hidden(self):
        ended = game("philadelphia", "challenge", starts_at="2000-01-01T10:00", ends_at="2000-01-01T16:00")
        with patch.object(start.storage, "list_games", return_value=[ended, game("san-francisco", "guided")]):
            text = TestClient(dashboard.build_app()).get("/start").text
        self.assertNotIn("Lost in Philadelphia", text)
        self.assertIn("Lost in San-Francisco", text)


if __name__ == "__main__":
    unittest.main()
