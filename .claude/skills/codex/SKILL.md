---
name: codex
description: Execute code tasks using Codex CLI. Use this skill whenever you need to write, edit, or modify code files. Codex provides test validation and SESSION continuity for better code quality.
---

# Codex Code Executor

Use this skill for **all code writing and editing tasks**. Codex provides:
- Automatic test validation (configurable coverage threshold)
- SESSION resume for context continuity across conversations
- Integration with Meridian TASK system

## When to Use

**ALWAYS use this skill when:**
- Creating new code files
- Editing existing code files
- Modifying configuration files that affect code behavior
- Writing or updating tests

**Exceptions (may write directly):**
- Single-line typo fixes
- Documentation-only changes (`.md` files)
- Pure configuration that doesn't require testing

## How to Use

### Basic Usage

Run the executor script with your task description:

```bash
.claude/skills/codex/scripts/codex-runner.py "Implement the login validation function in src/auth.ts"
```

### With File References

Use `@file` syntax to provide context:

```bash
.claude/skills/codex/scripts/codex-runner.py "@src/auth.ts Add email validation to the login function"
```

### From stdin

For complex multi-line tasks:

```bash
echo "Create a new React component for user profile display with the following features:
- Avatar image
- Username
- Bio section
- Edit button" | .claude/skills/codex/scripts/codex-runner.py
```

## Output

The script outputs:
- `SESSION_ID`: For resuming work in future sessions
- Execution result (success/failure)
- Any error messages

If a TASK is active, the SESSION_ID is automatically saved to the task context file.

## Configuration

Configure in `.meridian/config.yaml`:

```yaml
codex_executor:
  enabled: true                    # Master switch
  wrapper_command: "codex-wrapper" # Command to run
  coverage_threshold: 90           # Minimum test coverage %
  timeout: 7200                    # Execution timeout (seconds)
  session_resume: true             # Enable SESSION continuity
  fallback_to_claude: true         # Allow Claude to write if Codex fails
```

## Prerequisites

Install `codex-wrapper`:

```bash
# macOS Apple Silicon:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-arm64' \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# macOS Intel:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-amd64' \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# Linux amd64:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-linux-amd64' \
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper
```

## SESSION Resume

When `session_resume` is enabled and a previous SESSION_ID exists in the task context, Codex will automatically resume that session for continuity.

The SESSION_ID is stored in `TASK-###-context.md` under "Codex Sessions" section.
