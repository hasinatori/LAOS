from pathlib import Path

from utils.logger import log


class Dispatcher:
    def __init__(self, fs, process, terminal, windows, memory, self_modify=None, health=None, agents=None):
        self.fs = fs
        self.process = process
        self.terminal = terminal
        self.windows = windows
        self.memory = memory
        self.self_modify = self_modify
        self.health = health
        self.agents = agents or {}

    def dispatch(self, action: dict) -> dict:
        action_type = action.get("type", "")

        if action_type == "file":
            return self.fs.run(action)
        if action_type == "process":
            return self.process.run(action)
        if action_type == "terminal":
            return self.terminal.run(action)
        if action_type == "windows":
            return self.windows.run(action)
        if action_type == "vision":
            agent = self.agents.get("vision")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Vision agent not available"}
        if action_type == "web":
            agent = self.agents.get("web")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Web agent not available"}
        if action_type == "executor":
            agent = self.agents.get("executor")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Executor agent not available"}
        if action_type == "planner":
            agent = self.agents.get("planner")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Planner agent not available"}
        if action_type == "overlay":
            agent = self.agents.get("overlay")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Overlay agent not available"}
        if action_type == "background":
            agent = self.agents.get("background")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Background agent not available"}
        if action_type == "voice":
            agent = self.agents.get("voice")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "Voice agent not available"}
        if action_type == "memory":
            return self._handle_memory(action)
        if action_type == "meta":
            return self._handle_meta(action)
        if action_type == "self":
            if not self.self_modify:
                return {"ok": False, "error": "Self-modify not initialized"}
            return self.self_modify.run(action)
        if action_type == "system":
            agent = self.agents.get("system_optimizer")
            if agent:
                return agent.run(action)
            return {"ok": False, "error": "System optimizer not available"}

        log(f"Unknown action type: {action_type}", "WARNING")
        return {"ok": False, "error": f"Unknown action type: {action_type}"}

    def _handle_memory(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", {})

        if op == "store":
            self.memory.store(data["key"], data["value"])
            return {"ok": True, "result": f"Remembered: {data['key']} = {data['value']}"}

        if op == "recall":
            key = data.get("key", "")
            value = self.memory.recall(key)
            if value is not None:
                return {"ok": True, "result": f"{key} = {value}"}
            matches = self.memory.search_keys(key)
            if matches:
                lines = [f"{k} = {v}" for k, v in matches]
                return {"ok": True, "result": "\n".join(lines)}
            return {"ok": False, "error": f"No memory entry for: {key}"}

        return {"ok": False, "error": f"Unknown memory action: {op}"}

    def _handle_meta(self, action: dict) -> dict:
        op = action.get("action", "")
        data = action.get("data", "")

        if op == "help":
            return {"ok": True, "result": data, "display": True}
        if op == "mode":
            return {"ok": True, "result": f"Current mode: {data}"}
        if op == "health":
            if self.health:
                return self.health.run()
            return {"ok": False, "error": "Health check not available"}
        if op == "echo":
            return {"ok": True, "result": data}
        if op == "error":
            return {"ok": False, "error": data}

        return {"ok": False, "error": f"Unknown meta action: {op}"}
