# LAOS Roadmap

Revised phase plan with preemptive hardening and self-modification built in early.

---

## Phase 1 – MVP (done)

CLI agent, file/process ops, SQLite memory, risk + allow gate, mode system.

---

## Phase 1.5 – Hardening + Self-Modify (current)

**Goal:** Make the system safe to evolve its own codebase within the worktree.

| Area | What | Why (error prevention) |
|------|------|------------------------|
| Project root | `utils/paths.py` | Config/DB break when cwd changes |
| Worktree guard | `self_modify/worktree.py` | Path traversal, edits outside repo |
| Protected files | config `protected_paths` | Agent disables its own safety rails |
| Backup/Rollback | `.laos/backups/` | Broken patch bricks the app |
| Syntax validate | `ast.parse` before write | Save invalid Python |
| Single-match patch | exact one occurrence | Accidental mass replace |
| Recovery agent | wired on failures | Silent errors, no recovery path |
| Memory recall fix | SQL lookup by key | Duplicate keys lost in dict |

**Self-modify commands:** `self list`, `self read`, `self patch`, `self validate`, `self backups`, `self rollback`

---

## Phase 2 – Perception + Windows Control

- Screenshot (`mss`) + OCR (`pytesseract`)
- `pywinauto` / `pyautogui` for UI automation
- `health` diagnostics (deps, paths, DB, last backup)
- File logging (not just stdout)

**Deferred until worktree guard exists** – UI automation without bounds is high risk.

---

## Phase 3 – Intelligence Layer

- LLM-backed planner (hybrid/local per config)
- Sub-agent dispatcher (web, optimizer, executor)
- Task graph instead of keyword planner
- Self-modify: LLM proposes patches, human approves via allow gate

---

## Phase 4 – Presence

- Tkinter/PyQt chat window
- Desktop overlay
- Voice (push-to-talk)
- Optional background agent loop

---

## Self-Modify Safety Model

```
Risk 1  → self list, self read, self validate, self backups
Risk 4  → self rollback
Risk 5  → self patch (strict allow + backup + syntax check)
Blocked → protected file patch unless allow_protected=true
```

After patch: restart LAOS (`self reload` prints reminder).
