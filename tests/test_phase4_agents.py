import sys
import unittest
from unittest.mock import patch

from agents.background_agent import BackgroundAgent
from agents.voice_agent import VoiceAgent


class TestPhase4Agents(unittest.TestCase):
    def test_background_agent_lifecycle(self) -> None:
        agent = BackgroundAgent()
        start_result = agent.run({"action": "start"})
        self.assertTrue(start_result["ok"])
        status_result = agent.run({"action": "status"})
        self.assertTrue(status_result["ok"])
        self.assertIn("running", status_result["result"].lower())
        stop_result = agent.run({"action": "stop"})
        self.assertTrue(stop_result["ok"])

    def test_voice_agent_lifecycle(self) -> None:
        agent = VoiceAgent()
        start_result = agent.run({"action": "start"})
        self.assertTrue(start_result["ok"])
        status_result = agent.run({"action": "status"})
        self.assertTrue(status_result["ok"])
        self.assertIn("listening", status_result["result"].lower())
        stop_result = agent.run({"action": "stop"})
        self.assertTrue(stop_result["ok"])

    def test_overlay_agent_headless_safe(self) -> None:
        from agents.overlay_agent import OverlayAgent
        from types import SimpleNamespace

        dummy_overlay = SimpleNamespace(launch=lambda message: None)
        sys.modules["ui.overlay"] = dummy_overlay

        agent = OverlayAgent()
        result = agent.run({"action": "show"})

        self.assertTrue(result["ok"])
        self.assertEqual(result["result"], "Overlay shown: LAOS Overlay")
