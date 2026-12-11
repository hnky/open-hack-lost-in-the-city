import unittest
from unittest.mock import patch

from starlette.testclient import TestClient

import dashboard
import storage
import workshop_instructions


GAME = {"slug": "philadelphia", "display_name": "Lost in Philadelphia", "event_name": "Open Hack",
        "city": "Philadelphia", "player_mode": "challenge", "starts_at": "", "ends_at": "", "timezone": "UTC"}


class PlayerModeTests(unittest.TestCase):
    def test_player_override_wins_over_game_mode(self):
        self.assertEqual(storage.effective_player_mode(GAME, {}), "challenge")
        self.assertEqual(storage.effective_player_mode(GAME, {"player_mode": "guided"}), "guided")
        self.assertEqual(storage.effective_player_mode(GAME, {"player_mode": "bogus"}), "challenge")

    def test_set_and_clear_override_by_player_ref(self):
        records = {"key-1": {"player_ref": "ref-1"}}
        saved = {}
        with patch.object(storage, "list_players", return_value=records), \
             patch.object(storage, "get_player", side_effect=lambda slug, key: dict(records[key])), \
             patch.object(storage, "save_player", side_effect=lambda slug, key, data: saved.update({key: data})):
            self.assertTrue(storage.set_player_mode_by_ref("philadelphia", "ref-1", "guided"))
            self.assertEqual(saved["key-1"]["player_mode"], "guided")
            records["key-1"] = saved["key-1"]
            self.assertTrue(storage.set_player_mode_by_ref("philadelphia", "ref-1", None))
            self.assertNotIn("player_mode", saved["key-1"])
            self.assertFalse(storage.set_player_mode_by_ref("philadelphia", "missing", "guided"))

    def _page(self, path, cookies=None):
        with patch.object(storage, "get_game", return_value=GAME), \
             patch.object(storage, "load_quests", return_value={"city": "Philadelphia", "quests": []}):
            client = TestClient(dashboard.build_app())
            for name, value in (cookies or {}).items():
                client.cookies.set(name, value)
            return client.get(path, follow_redirects=False)

    def test_mode_cookie_selects_lesson_set(self):
        self.assertIn('data-player-mode="challenge"', self._page("/philadelphia/player").text)
        guided = self._page("/philadelphia/player", {"litc-mode-philadelphia": "guided"})
        self.assertIn('data-player-mode="guided"', guided.text)
        ignored = self._page("/philadelphia/player", {"litc-mode-philadelphia": "bogus"})
        self.assertIn('data-player-mode="challenge"', ignored.text)

    def test_lesson_from_other_mode_redirects_to_start(self):
        guided_lesson = sorted(workshop_instructions.GUIDED_DIR.glob("[0-9][0-9]_*.md"))[1].stem
        response = self._page(f"/philadelphia/player/{guided_lesson}")
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["location"], "/philadelphia/player")
        self.assertEqual(self._page("/philadelphia/player/no-such-lesson").status_code, 404)

    def test_guided_lessons_use_the_game_city(self):
        guided = {**GAME, "player_mode": "guided"}
        with patch.object(storage, "get_game", return_value=guided), \
             patch.object(storage, "load_quests", return_value={"city": "Philadelphia", "quests": []}):
            text = TestClient(dashboard.build_app()).get("/philadelphia/player/07_create_the_city_guide_knowledge_base").text
        self.assertIn("philadelphia-cityguide", text)
        self.assertIn("What neighborhood is Rittenhouse Square in?", text)
        self.assertNotIn("san-francisco-cityguide", text)
        self.assertEqual(workshop_instructions.city_variables("New York")["game_kb_name"], "new-york-cityguide")


if __name__ == "__main__":
    unittest.main()
