# LAOS – Local Agent Operating System

A local-first autonomous Windows agent that can **safely modify its own codebase** within the project worktree.

## Features

### Phase 1 (done)
- CLI chat, file/process ops, SQLite memory, risk + allow gate, modes A–E

### Phase 1.5 (current)
- **Self-modify engine** – read, patch, validate, backup, rollback (worktree-only)
- **Worktree guard** – no edits outside project root
- **Protected files** – safety modules blocked by default
- **Recovery agent** – hints after failures
- **Health check** – `health` command
- **Hardening** – project root detection, memory recall fix

See [ROADMAP.md](ROADMAP.md) for Phases 2–4.

## Quick Start

Python 3.11+ required. Phase 1.5 uses **stdlib only**.

```bash
cd LAOS
python main.py
```

Or double-click `start.bat`.

## Commands

| Command | Description |
|---------|-------------|
| `help` | All commands |
| `health` | System diagnostics |
| `self list [dir]` | List project source files |
| `self read <path>` | Read file in worktree |
| `self patch <path> \|\|\|old\|\|\|new\|\|\|` | Patch code (allow + backup) |
| `self validate [path]` | Check Python syntax |
| `self backups [hint]` | List backups |
| `self rollback <id> <path>` | Restore backup |
| `self reload` | Restart reminder |

Plus: `ls`, `read`, `write`, `create`, `delete`, `start`, `open`, `remember`, `recall`, `mode`, `exit`.

## Self-Modify Example

```
>> self read core/planner.py
>> self patch utils/logger.py |||stream=sys.stdout|||stream=sys.stderr|||
>> self validate utils/logger.py
>> self backups logger
>> self rollback 20250620_120000_utils_logger.py utils/logger.py
```

Every patch creates a backup in `.laos/backups/`. Restart LAOS after patching running modules.

## Config

`config.json` → `self_modify` section:

```json
{
  "self_modify": {
    "enabled": true,
    "allow_protected": false,
    "protected_paths": ["permissions/allow_gate.py", "permissions/risk_engine.py", "main.py"]
  }
}
```

## Architecture

```
Input → Memory → Mode → Planner → Preflight → Risk → Allow → Dispatcher
  → [SelfModify | Executors] → Memory → Recovery (on error)
```

## Roadmap

| Phase | Focus |
|-------|--------|
| 1.5 ✓ | Hardening + self-modify |
| 2 | Vision, Windows UI automation, file logging |
| 3 | LLM planner, sub-agents, AI-proposed patches |
| 4 | GUI overlay, voice, background agent |
