# meridian-integrated

**Meridian + Codex**: Zero-config Claude Code setup with optional Codex execution engine.

Combines [Meridian](https://github.com/markmdev/meridian)'s deterministic guardrails with [myclaude](https://github.com/cexll/myclaude)'s Codex parallel execution. You still chat normally while Claude orchestrates and Codex executes.

---

## Acknowledgements

This project integrates and extends two excellent Claude Code setups:

- **[Meridian](https://github.com/markmdev/meridian)** by [@markmdev](https://x.com/markmdev)
  Zero-config Claude Code setup with tasks, memory, and deterministic guardrails.

- **[myclaude](https://github.com/cexll/myclaude)** by [@cexll](https://github.com/cexll)
  Claude Code + Codex dual-agent architecture with parallel execution and SESSION management.

---

## Key Feature: Codex Executor

The main addition is an optional Codex execution engine that delegates code changes to `codex-wrapper`:

```
                    Meridian (Orchestrator)
                             │
               ┌─────────────┴─────────────┐
               │                           │
         codex_executor:              codex_executor:
         enabled: false               enabled: true
               │                           │
               ↓                           ↓
         Claude Code                 codex-wrapper
         (original Meridian)         (parallel + SESSION)
                                           │
                                     ┌─────┴─────┐
                                     ↓           ↓
                                  Success     Failure
                                     │           │
                                     ↓           ↓
                                  Done      fallback to
                                           Claude Code
```

**What this gives you:**

- **Parallel execution**: Multiple tasks run concurrently via codex-wrapper
- **SESSION resume**: Codex sessions persist in TASK context files
- **Coverage enforcement**: 90% test coverage threshold (configurable)
- **Graceful fallback**: Auto-degrades to Claude Code if Codex unavailable

---

## Quick Start

### Basic Installation (Original Meridian Experience)

```bash
# Clone this repo
git clone https://github.com/YOUR_USERNAME/meridian-integrated.git
cd meridian-integrated

# Copy to your project
cp -R .claude .meridian /path/to/your/project
cd /path/to/your/project

# Make hooks executable
find .claude -type f -name '*.py' -print0 | xargs -0 chmod +x
```

Open your project in Claude Code and chat normally in **PLAN MODE**. Done.

### Enable Codex Executor (Optional)

```bash
# 1. Install Codex CLI
npm install -g @openai/codex

# 2. Install codex-wrapper
# macOS Apple Silicon:
curl -fsSL "https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-arm64" \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# macOS Intel:
curl -fsSL "https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-amd64" \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# Linux amd64:
curl -fsSL "https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-linux-amd64" \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# 3. Enable in config
# Edit .meridian/config.yaml:
#   codex_executor:
#     enabled: true
```

---

## Use Plan Mode (Important)

**Describe work in Plan mode** so Claude proposes a plan you can approve.

When you approve the plan, a hook forces Claude to create a task (`TASK-###` folder with context) and update the backlog—every single time.

**Why Plan mode?**

- Planning quality improves (fewer back-and-forths)
- Exiting Plan mode triggers hooks to persist the task
- Your repo becomes the *single source of truth* for ongoing work
- Context survives compaction via TASK context files

> **Shortcut**: Press **Shift + Tab** to switch modes in Claude Code.

```
You (Plan mode) → Claude proposes plan → You approve → Hook creates TASK-### → Implementation
```

---

## Configuration

Edit `.meridian/config.yaml`:

```yaml
# Project type: hackathon | standard | production
project_type: standard

# Stack configuration (conditional guide loading)
stack:
  frontend: nextjs-react    # nextjs-react | vue | svelte | none
  backend: node-typescript  # node-typescript | python | go | none
  native: none              # swift-swiftui | none

# AI/Codex development patterns
ai_codex_mode: true

# Test-Driven Development (overrides all testing rules)
tdd_mode: false

# Review gates
plan_review_enabled: true
implementation_review_enabled: true

# Context preservation
pre_compaction_sync_enabled: true
pre_compaction_sync_threshold: 144000

# Codex Executor (the main integration)
codex_executor:
  enabled: false                # Set true to enable Codex delegation
  wrapper_command: "codex-wrapper"
  coverage_threshold: 90        # Prompts if below this %
  timeout: 7200                 # 2 hours
  parallel_enabled: true        # Enable parallel task execution
  session_resume: true          # Resume sessions from TASK context
  fallback_to_claude: true      # Auto-fallback on failure
```

---

## Stack Support

Framework-agnostic base guide + conditional stack-specific guides:

| Layer        | Options                                   | Guide File                          |
| ------------ | ----------------------------------------- | ----------------------------------- |
| **Frontend** | `nextjs-react`, `vue`, `svelte`, `none`   | `CODE_GUIDE_STACK_*.md`             |
| **Backend**  | `node-typescript`, `python`, `go`, `none` | `CODE_GUIDE_STACK_*.md`             |
| **Native**   | `swift-swiftui`, `none`                   | `CODE_GUIDE_STACK_SWIFT_SWIFTUI.md` |

**Precedence**: Baseline → Project-Type Addon → Stack Addon → TDD (if enabled)

### Example: iOS App with Swift/SwiftUI

```yaml
stack:
  frontend: none
  backend: none
  native: swift-swiftui
```

This loads `CODE_GUIDE_STACK_SWIFT_SWIFTUI.md` with TCA architecture patterns, iOS 17+ features (SwiftData, @Observable), and TestStore testing.

---

## What's Included

### From Meridian

- **Task management**: `TASK-###` folders with context files
- **Memory**: Append-only `memory.jsonl` for durable decisions
- **Deterministic hooks**: Enforce workflow steps (not just suggest)
- **Context preservation**: Re-inject guides/memory after compaction
- **Plan mode workflow**: Plans → Task folders → Backlog

### From myclaude

- **codex-wrapper**: Parallel execution with dependency ordering
- **SESSION management**: Resume Codex sessions across compaction
- **Coverage checking**: Enforce test coverage thresholds

### New Integrations

- **Codex executor hook**: Intercepts Edit/Write, delegates to codex-wrapper
- **Multi-stack architecture**: Framework-agnostic base + conditional guides
- **Native mobile support**: Swift/SwiftUI with TCA
- **AI/Codex mode**: CODE_GUIDE_ADDON_AI_CODEX.md for AI-native patterns

---

## Hooks

| Hook                          | Event                   | Purpose                                  |
| ----------------------------- | ----------------------- | ---------------------------------------- |
| `claude-init.py`              | SessionStart            | Inject guides, memory, backlog, docs     |
| `session-reload.py`           | Compaction              | Re-inject context after compaction       |
| `post-compact-guard.py`       | PreToolUse              | Block tools until required files read    |
| `pre-compaction-sync.py`      | PreToolUse              | Prompt to save context before compaction |
| `plan-review.py`              | ExitPlanMode            | Require plan-reviewer validation         |
| `plan-approval-reminder.py`   | PostExitPlanMode        | Create TASK folder, update backlog       |
| `pre-stop-update.py`          | Stop                    | Verify tests/lint/build before exit      |
| `permission-auto-approver.py` | PermissionRequest       | Auto-approve safe Meridian actions       |
| `codex-executor.py`           | PreToolUse (Edit/Write) | Delegate to codex-wrapper                |

---

## Skills

| Skill            | Purpose                                        |
| ---------------- | ---------------------------------------------- |
| `task-manager`   | Create TASK-### folders with context templates |
| `memory-curator` | Add/edit/delete entries in memory.jsonl        |

---

## Agents

| Agent                     | Purpose                              |
| ------------------------- | ------------------------------------ |
| `plan`                    | Create detailed implementation plans |
| `plan-reviewer`           | Validate plans before implementation |
| `implementation-reviewer` | Review code changes against specs    |

---

## How Codex Executor Works

When `codex_executor.enabled: true`:

1. **Hook intercepts** Edit/Write tool calls
2. **Check codex-wrapper** availability
3. **Build task** with file references and TASK context
4. **Execute** via codex-wrapper (parallel if multiple tasks)
5. **Parse result**: SESSION_ID, coverage, success/failure
6. **Update TASK context** with session info for resume
7. **Fallback** to Claude Code if Codex fails

### SESSION Resume

```markdown
## Codex Sessions (in TASK-###-context.md)

| Time | SESSION_ID | Coverage | Status |
|------|------------|----------|--------|
| 2025-12-08 14:00 | 019a7247... | 92% | success |
| 2025-12-08 14:30 | 019a7247... | 95% | success (resumed) |

Last Session ID: 019a7247-ac9d-71f3-89e2-a823dbd8fd14
```

After compaction, the hook reads `Last Session ID` and uses `codex-wrapper resume <SESSION_ID>` to continue.

---

## Comparison

| Feature                  | Meridian | myclaude | meridian-integrated    |
| ------------------------ | -------- | -------- | ---------------------- |
| Zero-config install      | Yes      | Yes      | Yes                    |
| Task management          | Yes      | No       | Yes                    |
| Memory (decisions)       | Yes      | No       | Yes                    |
| Deterministic hooks      | Yes      | No       | Yes                    |
| Codex parallel execution | No       | Yes      | Yes (optional)         |
| SESSION resume           | No       | Yes      | Yes (via TASK context) |
| Coverage enforcement     | No       | Yes      | Yes (configurable)     |
| Multi-stack guides       | No       | No       | Yes                    |
| Native mobile (Swift)    | No       | No       | Yes                    |

---

## FAQ

**Do I need Codex to use this?**
No. With `codex_executor.enabled: false` (default), it works exactly like original Meridian.

**What if Codex fails?**
With `fallback_to_claude: true` (default), it automatically falls back to Claude Code.

**Can I use my own stack not listed?**
Yes. Edit `CODE_GUIDE.md` directly or create your own `CODE_GUIDE_STACK_*.md`.

**How does SESSION resume work?**
The `codex-executor.py` hook saves Codex SESSION_IDs to TASK context files. After compaction, it reads the last session and uses `codex-wrapper resume` to continue.

---

## License

MIT

---

## Credits

- **Meridian**: [@markmdev](https://github.com/markmdev/meridian)
- **myclaude**: [@cexll](https://github.com/cexll/myclaude)
