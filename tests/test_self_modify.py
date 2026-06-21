import unittest
from pathlib import Path

from self_modify.engine import SelfModifyEngine


class TestSelfModifyEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(".").resolve()
        self.engine = SelfModifyEngine(self.root, {"enabled": True, "protected_paths": []})

    def test_parse_patch_payload(self) -> None:
        payload = SelfModifyEngine.parse_patch_payload("self patch README.md |||Hello|||Hello World|||")
        self.assertIsNotNone(payload)
        self.assertEqual(payload["path"], "README.md")
        self.assertEqual(payload["find"], "Hello")
        self.assertEqual(payload["replace"], "Hello World")
        self.assertFalse(payload["preview"])

    def test_parse_preview_payload(self) -> None:
        payload = SelfModifyEngine.parse_patch_payload("self preview README.md |||Hello|||Hello World|||")
        self.assertIsNotNone(payload)
        self.assertEqual(payload["path"], "README.md")
        self.assertEqual(payload["find"], "Hello")
        self.assertEqual(payload["replace"], "Hello World")
        self.assertTrue(payload["preview"])

    def test_parse_preview_payload_with_suffix(self) -> None:
        payload = SelfModifyEngine.parse_patch_payload("self patch README.md |||Hello|||Hello World|||--preview")
        self.assertIsNotNone(payload)
        self.assertEqual(payload["path"], "README.md")
        self.assertTrue(payload["preview"])
