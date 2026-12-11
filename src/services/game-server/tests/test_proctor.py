import json
import os
import unittest
from unittest.mock import patch

from starlette.testclient import TestClient

import dashboard
import proctor
from admin_auth import hash_password


class ProctorTests(unittest.TestCase):
    def setUp(self):
        sessions = {}
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, {"PROCTOR_PASSWORD": "test-only"}).start()
        self.verifier = patch.object(proctor.storage, "proctor_password_hash", return_value=None).start()
        patch.object(proctor.storage, "create_proctor_session", side_effect=lambda slug, k, v: sessions.__setitem__(k, v)).start()
        patch.object(proctor.storage, "proctor_session_expiry", side_effect=lambda slug, k: sessions.get(k, 0)).start()
        patch.object(proctor.storage, "delete_proctor_session", side_effect=lambda slug, k: sessions.pop(k, None)).start()
        patch.object(proctor.storage, "get_game", return_value={"slug": "philadelphia", "display_name": "Lost in Philadelphia"}).start()
        self.origin = "https://testserver"
        self.client = TestClient(dashboard.build_app(), base_url=self.origin)
        self.url = "/philadelphia/proctor"

    def submit(self, password):
        return self.client.post(self.url + "/login", data={"password": password}, headers={"Origin": self.origin})

    def test_login_screen_does_not_load_guide(self):
        with patch.object(proctor.storage, "get_game", return_value={"slug": "philadelphia"}), \
                patch.object(proctor.storage, "load_published") as lookup:
            response = self.client.get(self.url)
            self.assertIn("Proctor sign-in", response.text)
            self.assertNotIn("www-authenticate", response.headers)
            self.assertIn("no-store", response.headers["cache-control"])
            self.assertEqual(self.submit("wrong").status_code, 401)
            self.assertEqual(self.client.post(self.url + "/login", data={"password": "test-only"},
                                              headers={"Origin": "https://other.test"}).status_code, 403)
            with patch.dict(os.environ, {"PROCTOR_PASSWORD": ""}):
                self.assertEqual(self.client.get(self.url).status_code, 503)
            lookup.assert_not_called()
        with patch.object(proctor.storage, "get_game", return_value=None):
            self.assertEqual(self.client.get("/nowhere/proctor").status_code, 404)

    def test_pre_event_brief_rotation_and_logout(self):
        doc = json.loads((proctor.BASE_DIR / "quests-philadelphia.json").read_text())
        doc["quests"][0]["missions"][1]["valid_answers"] = ["published answer"]
        game = {"event_name": "Future event", "starts_at": "2099-01-01T10:00:00Z"}
        with patch.object(proctor.storage, "get_game", return_value=game), \
             patch.object(proctor.storage, "load_published", return_value=(7, doc)):
            response = self.submit("test-only")
            for value in ("Future event", "v7", "published answer", "philadelphia-door-note.png",
                          "Market Dash", "read_secret_note", "ask_agent42", "knowledge_base_retrieve", "Code for this challenge: agent.py"):
                self.assertIn(value, response.text)
            self.assertNotIn("test-only", response.text)
            self.assertEqual(self.client.get("/player-reference/agent.py").status_code, 404)
            self.verifier.return_value = hash_password("new test password")
            self.assertIn("Proctor sign-in", self.client.get(self.url).text)
            self.assertEqual(self.submit("test-only").status_code, 401)
            self.assertIn("published answer", self.submit("new test password").text)
            self.client.post(self.url + "/logout", headers={"Origin": self.origin})
            self.assertIn("Proctor sign-in", self.client.get(self.url).text)

    def test_map_needs_sign_in_and_keeps_the_key_server_side(self):
        doc = json.load(open("quests-philadelphia.json"))
        patch.object(proctor.storage, "load_published", return_value=(3, doc)).start()
        fetched = patch.object(proctor, "_fetch_map", return_value=b"png").start()
        proctor._map_cache.clear()
        with patch.dict(os.environ, {"AZURE_MAPS_KEY": "secret-key"}):
            self.assertEqual(self.client.get(self.url + "/map.png").status_code, 401)
            self.client.post(self.url + "/login", data={"password": "test-only"}, headers={"Origin": self.origin},
                             follow_redirects=False)
            response = self.client.get(self.url + "/map.png?quest=0")
            self.assertEqual((response.status_code, response.content), (200, b"png"))
            self.assertEqual(fetched.call_args.args[1], "secret-key")
            self.assertNotIn(b"secret-key", response.content)
            self.assertEqual(self.client.get(self.url + "/map.png?quest=9").status_code, 404)

    def test_each_challenge_has_a_complete_agent_file(self):
        steps = proctor.BASE_DIR.parents[1] / "agents" / "player" / "steps"
        listings = proctor._agent_listings(steps)
        self.assertEqual(len(listings), proctor.STEPS)
        for number in range(1, proctor.STEPS + 1):
            compile((steps / f"agent_{number}.py").read_text(encoding="utf-8"), f"agent_{number}.py", "exec")
        later = [sum(new for _, new in listing) for listing in listings[1:]]
        self.assertTrue(all(count > 0 for count in later))

    def test_frame_fits_every_stop(self):
        stops = [{"lat": 39.9496, "lng": -75.1718}, {"lat": 39.9533, "lng": -75.1592}, {"lat": 40.1, "lng": -75.5}]
        lng, lat, zoom = proctor._frame(stops, 1200, 800)
        self.assertTrue(0 < zoom < 20)
        self.assertTrue(-75.5 < lng < -75.1 and 39.9 < lat < 40.2)

