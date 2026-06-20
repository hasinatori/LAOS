import json
from pathlib import Path

from agents.recovery_agent import RecoveryAgent
from core.dispatcher import Dispatcher
from core.mode_manager import ModeManager
from core.planner import Planner
from execution.file_system import FileSystemExecutor
from execution.process_manager import ProcessManager
from execution.terminal import TerminalExecutor
from execution.windows_control import WindowsControl
from memory.memory_core import Memory
from permissions.allow_gate import AllowGate
from permissions.risk_engine import RiskEngine
from self_modify.engine import SelfModifyEngine
from utils.health import HealthCheck
from utils.logger import log, setup
from utils.paths import find_project_root


class CoreAgent:
    def __init__(self, config_path: str | None = None):
        self.root = find_project_root()
        config_file = self.root / (config_path or "config.json")
        self.config = self._load_config(config_file)
        setup(self.config.get("log_level", "INFO"))

        memory_db = self.config.get("memory_db", "memory/db.sqlite")
        if not Path(memory_db).is_absolute():
            memory_db = str(self.root / memory_db)

        self.self_config = self.config.get("self_modify", {})
        protected = self.self_config.get("protected_paths", [])

        self.memory = Memory(memory_db)
        self.mode = ModeManager(self.config.get("default_mode", "A"))
        self.planner = Planner()
        self.risk = RiskEngine(protected_paths=protected)
        self.allow = AllowGate()
        self.recovery = RecoveryAgent()

        self.fs = FileSystemExecutor()
        self.process = ProcessManager()
        self.terminal = TerminalExecutor(enabled=self.config.get("allow_terminal", False))
        self.windows = WindowsControl()
        self.self_modify = SelfModifyEngine(self.root, self.self_config)
        self.health = HealthCheck(self.root, self.memory, self.config, self.self_config)

        self.dispatcher = Dispatcher(
            fs=self.fs,
            process=self.process,
            terminal=self.terminal,
            windows=self.windows,
            memory=self.memory,
            self_modify=self.self_modify,
            health=self.health,
        )

        log(f"CoreAgent initialized at {self.root}", "INFO")

    def _preflight(self, action: dict) -> dict | None:
        if action.get("type") != "self" or action.get("action") != "patch":
            return None
        path = action.get("data", {}).get("path", "")
        if self.self_modify.guard.is_protected(path) and not self.self_config.get("allow_protected", False):
            return {
                "ok": False,
                "error": f"Protected file blocked: {path} (enable allow_protected in config)",
            }
        return None

    def _load_config(self, path: Path) -> dict:
        if not path.exists():
            log(f"Config not found: {path}", "WARNING")
            return {}
        with path.open(encoding="utf-8") as f:
            return json.load(f)

    def handle(self, user_input: str) -> bool:
        text = user_input.strip()
        if text.lower() in ("exit", "quit", "q"):
            return False

        self.memory.log_message("user", text)
        context = self.memory.get_context()
        mode = self.mode.select(text, context)
        plan = self.planner.create(text, mode)

        if not plan:
            return True

        log(f"Mode {mode} ({self.mode.label(mode)}) – {len(plan)} action(s)", "DEBUG")

        for action in plan:
            result = self.execute_action(action)
            self._print_result(result)

        return True

    def execute_action(self, action: dict) -> dict:
        blocked = self._preflight(action)
        if blocked:
            return blocked

        risk = self.risk.evaluate(action)
        log(
            f"Action {action.get('type')}/{action.get('action')} – risk {risk} ({self.risk.label(risk)})",
            "DEBUG",
        )

        extra = ""
        if self.risk.is_protected_self_patch(action):
            extra = "Protected file – patch may disable safety rails"

        if risk >= 4:
            if not self.allow.request(action, risk, extra_warning=extra):
                return {"ok": False, "error": "[BLOCKED] Action denied"}
        elif risk == 3:
            if not self.allow.confirm_optional(action):
                return {"ok": False, "error": "[SKIPPED] User declined"}

        try:
            result = self.dispatcher.dispatch(action)
            if not result.get("ok"):
                recovered = self.recovery.handle(result, action)
                if recovered:
                    return recovered
            elif result.get("ok"):
                self.memory.store(
                    f"last_{action.get('type')}_{action.get('action')}",
                    str(result.get("result", ""))[:500],
                )
            return result
        except Exception as exc:
            log(f"Execution error: {exc}", "ERROR")
            result = {"ok": False, "error": str(exc)}
            recovered = self.recovery.handle(result, action)
            return recovered or result

    def _print_result(self, result: dict) -> None:
        if result.get("display") and result.get("result"):
            print(result["result"])
            if result.get("recovery"):
                print(f"[HINT] {result['recovery']}")
            return
        if result.get("ok"):
            print(f"[OK] {result.get('result', 'Done')}")
        else:
            print(f"[ERR] {result.get('error', 'Unknown error')}")
            if result.get("recovery"):
                print(f"[HINT] {result['recovery']}")

    def shutdown(self) -> None:
        self.memory.close()
        log("LAOS shutdown", "INFO")
