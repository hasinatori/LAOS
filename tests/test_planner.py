import unittest

from agents.planner_agent import PlannerAgent
from core.planner import Planner


class TestPlannerAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = PlannerAgent()
        self.planner = Planner(self.agent)

    def test_create_file_with_content(self) -> None:
        plan = self.planner.create("plan create file example.txt with content Hello world", "C")
        self.assertEqual(len(plan), 2)
        self.assertEqual(plan[0]["type"], "file")
        self.assertEqual(plan[0]["action"], "create")
        self.assertEqual(plan[1]["action"], "write")
        self.assertEqual(plan[1]["data"]["content"], "Hello world")

    def test_append_file_with_content(self) -> None:
        plan = self.planner.create("plan append file example.txt with content Hello again", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["type"], "file")
        self.assertEqual(plan[0]["action"], "append")

    def test_delete_file(self) -> None:
        plan = self.planner.create("plan delete file example.txt", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["action"], "delete")

    def test_create_directory(self) -> None:
        plan = self.planner.create("plan create directory new_folder", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["action"], "mkdir")

    def test_web_fetch_parsing(self) -> None:
        plan = self.planner.create("web fetch https://example.com", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["type"], "web")
        self.assertEqual(plan[0]["action"], "fetch")
        self.assertEqual(plan[0]["data"]["url"], "https://example.com")

    def test_fetch_parsing(self) -> None:
        plan = self.planner.create("fetch https://example.com", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["type"], "web")
        self.assertEqual(plan[0]["action"], "fetch")
        self.assertEqual(plan[0]["data"]["url"], "https://example.com")

    def test_web_open_parsing(self) -> None:
        plan = self.planner.create("web open https://example.com", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["type"], "web")
        self.assertEqual(plan[0]["action"], "open")
        self.assertEqual(plan[0]["data"]["url"], "https://example.com")

    def test_browser_open_parsing(self) -> None:
        plan = self.planner.create("browser open https://example.com", "C")
        self.assertEqual(len(plan), 1)
        self.assertEqual(plan[0]["type"], "web")
        self.assertEqual(plan[0]["action"], "open")
        self.assertEqual(plan[0]["data"]["url"], "https://example.com")

    def test_unknown_task_returns_error(self) -> None:
        plan = self.planner.create("plan do something unknown", "C")
        self.assertEqual(plan[0]["type"], "meta")
        self.assertEqual(plan[0]["action"], "error")
