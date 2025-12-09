#!/usr/bin/env python3
"""
Codex Runner - Skill-based code execution via codex-wrapper.

This script replaces the hook-based approach, providing a stable
interface for Claude to delegate code writing to Codex.

Usage:
    codex-runner.py "task description"
    echo "task description" | codex-runner.py
"""

import os
import subprocess
import sys
from pathlib import Path

# Add lib to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "hooks" / "lib"))

try:
    from config import (
        get_codex_config,
        get_active_task,
        get_last_session_id,
        update_task_context_session,
    )
except ImportError:
    # Fallback if config module not available
    def get_codex_config(base_dir):
        return {
            'enabled': True,
            'wrapper_command': 'codex-wrapper',
            'coverage_threshold': 90,
            'timeout': 7200,
            'session_resume': True,
            'fallback_to_claude': True,
        }

    def get_active_task(base_dir):
        return None

    def get_last_session_id(base_dir, task):
        return None

    def update_task_context_session(base_dir, task, session_id, coverage=None, status='success'):
        return False


def check_codex_available(wrapper_command: str) -> bool:
    """Check if codex-wrapper is installed and available."""
    try:
        result = subprocess.run(
            [wrapper_command, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False


def extract_session_id(output: str) -> str | None:
    """Extract SESSION_ID from codex-wrapper output."""
    for line in output.split('\n'):
        line = line.strip()
        if line.startswith('SESSION_ID:'):
            session_id = line.split(':', 1)[1].strip()
            if session_id:
                return session_id
    return None


def execute_codex(config: dict, task_content: str, workdir: str,
                  session_id: str | None = None) -> tuple[bool, str, str | None]:
    """Execute codex-wrapper and return (success, output, new_session_id)."""
    wrapper = config['wrapper_command']
    timeout = config['timeout']

    # Build command based on resume mode
    if session_id and config['session_resume']:
        cmd = [wrapper, "resume", session_id, "-", workdir]
    else:
        cmd = [wrapper, "-", workdir]

    try:
        result = subprocess.run(
            cmd,
            input=task_content,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        output = result.stdout
        if result.stderr:
            output += "\n" + result.stderr

        new_session_id = extract_session_id(output)

        return result.returncode == 0, output, new_session_id

    except subprocess.TimeoutExpired:
        return False, f"Codex execution timed out after {timeout} seconds", None
    except (FileNotFoundError, OSError) as e:
        return False, f"Failed to execute codex-wrapper: {e}", None


def print_installation_instructions():
    """Print codex-wrapper installation instructions."""
    print("""
codex-wrapper not found. Please install it:

# macOS Apple Silicon:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-arm64' \\
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# macOS Intel:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-darwin-amd64' \\
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper

# Linux amd64:
curl -fsSL 'https://github.com/cexll/myclaude/releases/latest/download/codex-wrapper-linux-amd64' \\
  -o /usr/local/bin/codex-wrapper && chmod +x /usr/local/bin/codex-wrapper
""")


def main():
    # Get project directory
    cwd = os.getcwd()
    claude_project_dir = os.environ.get("CLAUDE_PROJECT_DIR", cwd)
    base_dir = Path(claude_project_dir)

    # Get codex config
    config = get_codex_config(base_dir)

    # Check if enabled
    if not config['enabled']:
        print("Codex executor is disabled in config.")
        print("Enable it by setting 'codex_executor.enabled: true' in .meridian/config.yaml")
        sys.exit(1)

    # Check codex-wrapper availability
    if not check_codex_available(config['wrapper_command']):
        if config['fallback_to_claude']:
            print("codex-wrapper not available. Fallback enabled - Claude may write code directly.")
            sys.exit(1)
        else:
            print_installation_instructions()
            sys.exit(1)

    # Get task content from args or stdin
    if len(sys.argv) > 1:
        task_content = ' '.join(sys.argv[1:])
    elif not sys.stdin.isatty():
        task_content = sys.stdin.read()
    else:
        print("Usage: codex-runner.py \"task description\"")
        print("       echo \"task description\" | codex-runner.py")
        sys.exit(1)

    if not task_content.strip():
        print("Error: No task content provided")
        sys.exit(1)

    # Get active task (for context and SESSION resume)
    task = get_active_task(base_dir)

    # Add task context reference if available
    if task:
        task_id = task.get('id', '')
        task_path = task.get('path', '')
        if task_id and task_path:
            id_part = task_id if task_id.startswith('TASK-') else f"TASK-{task_id}"
            context_ref = f"@{task_path}{id_part}-context.md\n\n"
            task_content = context_ref + task_content

    # Get last session ID for resume (if enabled)
    last_session_id = None
    if config['session_resume'] and task:
        last_session_id = get_last_session_id(base_dir, task)
        if last_session_id:
            print(f"Resuming SESSION: {last_session_id[:12]}...")

    # Execute codex-wrapper
    print("Executing codex-wrapper...")
    success, output, session_id = execute_codex(
        config, task_content, str(base_dir), last_session_id
    )

    # Print output
    print(output)

    if success:
        if session_id:
            print(f"\nSESSION_ID: {session_id}")

            # Update task context with session info
            if task:
                if update_task_context_session(base_dir, task, session_id):
                    print("Task context updated with session info.")
                else:
                    print("Note: Could not update task context.")

        print("\nCodex execution completed successfully.")
        sys.exit(0)
    else:
        print("\nCodex execution failed.")
        if config['fallback_to_claude']:
            print("Fallback enabled - Claude may write code directly.")
        sys.exit(1)


if __name__ == "__main__":
    main()
