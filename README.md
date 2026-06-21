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

Start with optional GUI:

```bash
python main.py --gui
```

Or double-click `start.bat`.

> Note: `overlay show` may not display in headless containers. The app handles this gracefully and continues running.

## Commands

| Command | Description |
|---------|-------------|
| `help` | All commands |
| `health` | System diagnostics |
| `plan <task>` | Decompose a task into executable actions |
| `task <task>` | Synonym for `plan` |
| `self list [dir]` | List project source files |
| `self read <path>` | Read file in worktree |
| `self patch <path> \|\|\|old\|\|\|new\|\|\|` | Patch code (allow + backup) |
| `self preview <path> \|\|\|old\|\|\|new\|\|\|` | Preview a patch without applying it |
| `self propose <path> \|\|\|old\|\|\|new\|\|\|` | Suggest a patch preview |
| `self validate [path]` | Check Python syntax |
| `self backups [hint]` | List backups |
| `self rollback <id> <path>` | Restore backup |
| `self reload` | Restart reminder |
| `overlay show` | Show desktop overlay |
| `background start|stop|status` | Manage background agent |
| `voice start|stop|status` | Manage voice placeholder |

Plus: `ls`, `read`, `write`, `create`, `delete`, `start`, `open`, `remember`, `recall`, `mode`, `exit`.

## Self-Modify Example

```
>> self read core/planner.py
>> self patch utils/logger.py |||stream=sys.stdout|||stream=sys.stderr|||
>> self preview utils/logger.py |||stream=sys.stdout|||stream=sys.stderr|||
>> self validate utils/logger.py
>> self backups logger
>> self rollback 20250620_120000_utils_logger.py utils/logger.py
```

More examples:
```
>> plan create file notes.txt with content Hello from LAOS
>> plan append file notes.txt with content "\nAdded another line"
>> overlay show
>> background start
>> background status
>> voice status
>> fetch example.com
>> browser open https://example.com
```

Note: In headless or GUI-less environments, `overlay show` and `click <x> <y>` fall back safely rather than failing.

Every patch creates a backup in `.laos/backups/`. Restart LAOS after patching running modules.

## Planner examples

```
>> plan create file notes.txt with content Hello from LAOS
>> plan append file notes.txt with content "\nAdded another line"
>> plan delete file notes.txt
>> task create directory my_folder
```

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

## Tests

Run unit tests from the project root:

```bash
python -m unittest discover tests
```

Or use the bundled helper script:

```bash
bash run_tests.sh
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
