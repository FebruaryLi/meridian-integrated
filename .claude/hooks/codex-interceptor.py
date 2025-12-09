#!/usr/bin/env python3
"""
Codex Interceptor Hook (v2)

Blocks direct Edit/Write operations on code files.
Forces usage of Codex skill for code changes.

Improvements over v1:
- Structured JSON output for denials
- Logging for debugging
- Path normalization
- Configuration-driven exceptions
"""
import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Code file extensions that require Codex
CODE_EXTENSIONS = {
    ".py", ".ts", ".js", ".tsx", ".jsx",
    ".swift", ".go", ".rs", ".java", ".kt",
    ".c", ".cpp", ".h", ".hpp", ".cs"
}

# Default exceptions (can be extended via config)
DEFAULT_ALLOWED_PATTERNS = [
    "__init__.py",
    ".claude/plans/",
    "conftest.py",
]

# Non-code extensions always allowed
ALLOWED_EXTENSIONS = {
    ".md", ".yaml", ".yml", ".json", ".toml",
    ".txt", ".csv", ".html", ".css", ".xml",
}


def get_project_dir() -> Path:
    """Get project directory from environment or current dir."""
    return Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()


def log_interception(file_path: str, blocked: bool, reason: str = ""):
    """Log interceptions for debugging."""
    try:
        log_path = get_project_dir() / ".meridian" / ".codex-interceptor.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "file_path": file_path,
            "blocked": blocked,
            "reason": reason
        }
        with open(log_path, 'a') as f:
            f.write(json.dumps(entry) + '\n')
    except Exception:
        pass  # Never fail on logging


def get_allowed_patterns() -> list:
    """Load allowed patterns from config or use defaults."""
    try:
        config_path = get_project_dir() / ".meridian" / "config.yaml"
        if config_path.exists():
            import yaml
            with open(config_path) as f:
                config = yaml.safe_load(f) or {}
            codex_config = config.get("codex_executor", {})
            extra = codex_config.get("exceptions", [])
            return DEFAULT_ALLOWED_PATTERNS + extra
    except Exception:
        pass
    return DEFAULT_ALLOWED_PATTERNS


def is_code_file(file_path: str) -> bool:
    """Check if file is a code file that requires Codex."""
    try:
        path = Path(file_path)
        ext = path.suffix.lower()

        # Non-code extension: always allow
        if ext in ALLOWED_EXTENSIONS:
            return False

        # Not a code extension: allow
        if ext not in CODE_EXTENSIONS:
            return False

        # Check allowed patterns (exceptions)
        allowed_patterns = get_allowed_patterns()
        path_str = str(path)
        for pattern in allowed_patterns:
            if pattern in path_str:
                return False

        return True
    except Exception:
        return False  # Allow on error


def create_block_response(file_path: str) -> dict:
    """Create structured block response."""
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"""[BLOCKED]: Direct code editing not allowed.

File: {file_path}

You MUST use the Codex skill for code changes:
  python3 .claude/skills/codex/scripts/codex-runner.py "your task description"

Exceptions (allowed without Codex):
  - Documentation files (.md)
  - Configuration files (.yaml, .json, .toml)
  - Single-line typo fixes (state reason explicitly)
  - __init__.py files

If this is a legitimate exception, explain why in your response."""
        }
    }


def main() -> int:
    try:
        stdin_data = sys.stdin.read()
        if not stdin_data.strip():
            return 0
        input_data = json.loads(stdin_data)
    except (json.JSONDecodeError, TypeError):
        return 0  # Allow if we can't parse

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    # Only intercept Edit and Write
    if tool_name not in ("Edit", "Write"):
        return 0

    # Get file path from tool input
    file_path = ""
    if isinstance(tool_input, dict):
        file_path = tool_input.get("file_path", "")

    if not file_path:
        log_interception("(no path)", False, "no file_path in input")
        return 0

    # Check if it's a code file
    if is_code_file(file_path):
        log_interception(file_path, True, "code file requires Codex")
        response = create_block_response(file_path)
        print(json.dumps(response))
        return 0  # Return 0 but deny via JSON structure

    log_interception(file_path, False, "not a code file or in exceptions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
