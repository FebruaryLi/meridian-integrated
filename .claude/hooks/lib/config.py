"""
Shared configuration helpers for Meridian hooks.
"""

from pathlib import Path


# =============================================================================
# PATH CONSTANTS
# =============================================================================
MERIDIAN_CONFIG = ".meridian/config.yaml"
REQUIRED_CONTEXT_CONFIG = ".meridian/required-context-files.yaml"
PENDING_READS_DIR = ".meridian/.pending-context-reads"
PRE_COMPACTION_FLAG = ".meridian/.pre-compaction-synced"
PLAN_REVIEW_FLAG = ".meridian/.plan-review-blocked"


# =============================================================================
# YAML PARSING (simple, no dependencies)
# =============================================================================
def get_config_value(content: str, key: str, default: str = "") -> str:
    """Get a simple key: value from YAML content."""
    for line in content.split('\n'):
        stripped = line.strip()
        if stripped.startswith(f'{key}:'):
            return stripped.split(':', 1)[1].strip().strip('"\'')
    return default


def parse_yaml_list(content: str, key: str) -> list[str]:
    """Parse a simple YAML list under a key."""
    lines = content.split('\n')
    result = []
    in_section = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#') or not stripped:
            continue

        if stripped.startswith(f'{key}:'):
            in_section = True
            continue

        if in_section and not line.startswith(' ') and not line.startswith('\t') and ':' in stripped:
            break

        if in_section and stripped.startswith('- '):
            result.append(stripped[2:].strip())

    return result


def parse_yaml_dict(content: str, key: str) -> dict[str, str]:
    """Parse a simple YAML dict under a key."""
    lines = content.split('\n')
    result = {}
    in_section = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#') or not stripped:
            continue

        if stripped.startswith(f'{key}:'):
            in_section = True
            continue

        if in_section and not line.startswith(' ') and not line.startswith('\t') and ':' in stripped:
            break

        if in_section and ':' in stripped:
            k, v = stripped.split(':', 1)
            result[k.strip()] = v.strip()

    return result


# =============================================================================
# CONFIG FILE HELPERS
# =============================================================================
def read_file(path: Path) -> str:
    """Read file content or return missing marker."""
    if path.is_file():
        return path.read_text()
    return f"(missing: {path})\n"


def get_project_config(base_dir: Path) -> dict:
    """Read project config and return as dict with defaults."""
    config = {
        'project_type': 'standard',
        'tdd_mode': False,
        'plan_review_enabled': True,
        'implementation_review_enabled': True,
        'pre_compaction_sync_enabled': True,
        'pre_compaction_sync_threshold': 150000,
    }

    config_path = base_dir / MERIDIAN_CONFIG
    if not config_path.exists():
        return config

    try:
        content = config_path.read_text()

        # Project type
        pt = get_config_value(content, 'project_type')
        if pt in ('hackathon', 'standard', 'production'):
            config['project_type'] = pt

        # TDD mode
        tdd = get_config_value(content, 'tdd_mode')
        config['tdd_mode'] = tdd.lower() in ('true', 'yes', 'on', '1')

        # Plan review
        pr = get_config_value(content, 'plan_review_enabled')
        if pr:
            config['plan_review_enabled'] = pr.lower() != 'false'

        # Implementation review
        ir = get_config_value(content, 'implementation_review_enabled')
        if ir:
            config['implementation_review_enabled'] = ir.lower() != 'false'

        # Pre-compaction sync
        pcs = get_config_value(content, 'pre_compaction_sync_enabled')
        if pcs:
            config['pre_compaction_sync_enabled'] = pcs.lower() != 'false'

        # Threshold
        threshold = get_config_value(content, 'pre_compaction_sync_threshold')
        if threshold:
            try:
                config['pre_compaction_sync_threshold'] = int(threshold)
            except ValueError:
                pass

    except IOError:
        pass

    return config


def get_required_files(base_dir: Path) -> list[str]:
    """Get list of required context files based on config."""
    config_path = base_dir / REQUIRED_CONTEXT_CONFIG
    if not config_path.exists():
        return [
            ".meridian/prompts/agent-operating-manual.md",
            ".meridian/CODE_GUIDE.md",
            ".meridian/memory.jsonl",
            ".meridian/task-backlog.yaml",
            ".meridian/relevant-docs.md",
        ]

    content = config_path.read_text()
    files = parse_yaml_list(content, 'core')

    # Get project config for conditional files
    project_config = get_project_config(base_dir)

    # Add project type addon
    addons = parse_yaml_dict(content, 'project_type_addons')
    project_type = project_config['project_type']
    if project_type in addons:
        addon_path = addons[project_type]
        if (base_dir / addon_path).exists():
            files.append(addon_path)

    # Add TDD addon if enabled
    if project_config['tdd_mode']:
        tdd_addon = get_config_value(content, 'tdd_addon')
        if tdd_addon and (base_dir / tdd_addon).exists():
            files.append(tdd_addon)

    # Add stack frontend addon
    stack_config = get_stack_config(base_dir)
    stack_frontend_addons = parse_yaml_dict(content, 'stack_frontend_addons')
    frontend_stack = stack_config['frontend']
    if frontend_stack and frontend_stack != 'none' and frontend_stack in stack_frontend_addons:
        addon_path = stack_frontend_addons[frontend_stack]
        if (base_dir / addon_path).exists():
            files.append(addon_path)

    # Add stack backend addon
    stack_backend_addons = parse_yaml_dict(content, 'stack_backend_addons')
    backend_stack = stack_config['backend']
    if backend_stack and backend_stack != 'none' and backend_stack in stack_backend_addons:
        addon_path = stack_backend_addons[backend_stack]
        if (base_dir / addon_path).exists():
            files.append(addon_path)

    # Add stack native addon
    stack_native_addons = parse_yaml_dict(content, 'stack_native_addons')
    native_stack = stack_config['native']
    if native_stack and native_stack != 'none' and native_stack in stack_native_addons:
        addon_path = stack_native_addons[native_stack]
        if (base_dir / addon_path).exists():
            files.append(addon_path)

    # Add AI/Codex addon if enabled
    if get_ai_codex_mode(base_dir):
        ai_addon = get_config_value(content, 'ai_codex_addon')
        if ai_addon and (base_dir / ai_addon).exists():
            files.append(ai_addon)

    return files


def get_additional_review_files(base_dir: Path, absolute: bool = False) -> list[str]:
    """Get list of additional files for implementation/plan review.

    Args:
        base_dir: Base directory of the project
        absolute: If True, return absolute paths; otherwise relative paths
    """
    files = [".meridian/CODE_GUIDE.md", ".meridian/memory.jsonl"]
    project_config = get_project_config(base_dir)

    if project_config['project_type'] == 'hackathon':
        addon = ".meridian/CODE_GUIDE_ADDON_HACKATHON.md"
        if (base_dir / addon).exists():
            files.append(addon)
    elif project_config['project_type'] == 'production':
        addon = ".meridian/CODE_GUIDE_ADDON_PRODUCTION.md"
        if (base_dir / addon).exists():
            files.append(addon)

    if absolute:
        return [str(base_dir / f) for f in files]
    return files


# =============================================================================
# FLAG FILE HELPERS
# =============================================================================
def cleanup_flag(base_dir: Path, flag_path: str) -> None:
    """Delete a flag file if it exists."""
    path = base_dir / flag_path
    try:
        if path.exists():
            path.unlink()
    except Exception:
        pass


def create_flag(base_dir: Path, flag_path: str) -> None:
    """Create a flag file."""
    path = base_dir / flag_path
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    except Exception:
        pass


def flag_exists(base_dir: Path, flag_path: str) -> bool:
    """Check if a flag file exists."""
    return (base_dir / flag_path).exists()


# =============================================================================
# PENDING READS DIRECTORY HELPERS
# =============================================================================
def create_pending_reads(base_dir: Path, files: list[str]) -> None:
    """Create pending reads directory with marker files for each required file."""
    pending_dir = base_dir / PENDING_READS_DIR

    # Clean up any existing directory
    if pending_dir.exists():
        try:
            for f in pending_dir.iterdir():
                f.unlink()
            pending_dir.rmdir()
        except Exception:
            pass

    # Create fresh directory with marker files
    try:
        pending_dir.mkdir(parents=True, exist_ok=True)
        for i, file_path in enumerate(files):
            marker = pending_dir / f"{i}.pending"
            marker.write_text(file_path)
    except Exception:
        pass


def get_pending_reads(base_dir: Path) -> list[str]:
    """Get list of pending files from marker directory."""
    pending_dir = base_dir / PENDING_READS_DIR

    if not pending_dir.exists() or not pending_dir.is_dir():
        return []

    files = []
    try:
        for marker in sorted(pending_dir.iterdir()):
            if marker.suffix == ".pending":
                files.append(marker.read_text().strip())
    except Exception:
        pass

    return files


def remove_pending_read(base_dir: Path, file_path: str) -> bool:
    """Remove a file from pending reads. Returns True if found and removed."""
    pending_dir = base_dir / PENDING_READS_DIR

    if not pending_dir.exists():
        return False

    normalized_target = str(Path(file_path).resolve())

    try:
        for marker in pending_dir.iterdir():
            if marker.suffix == ".pending":
                pending_file = marker.read_text().strip()
                try:
                    normalized_pending = str(Path(pending_file).resolve())
                except Exception:
                    normalized_pending = pending_file

                if normalized_pending == normalized_target:
                    marker.unlink()  # Atomic delete
                    return True
    except Exception:
        pass

    return False


def cleanup_pending_reads(base_dir: Path) -> None:
    """Remove pending reads directory if empty."""
    pending_dir = base_dir / PENDING_READS_DIR

    if not pending_dir.exists():
        return

    try:
        remaining = list(pending_dir.iterdir())
        if not remaining:
            pending_dir.rmdir()
    except Exception:
        pass


# =============================================================================
# TASK BACKLOG HELPERS
# =============================================================================
COMPLETED_STATUSES = ('done', 'completed', 'finished', 'cancelled', 'archived')


def get_in_progress_tasks(base_dir: Path) -> list[dict]:
    """Parse task-backlog.yaml and return all non-completed tasks."""
    backlog_path = base_dir / ".meridian" / "task-backlog.yaml"
    if not backlog_path.exists():
        return []

    try:
        content = backlog_path.read_text()
    except IOError:
        return []

    tasks = []
    current_task = {}
    in_tasks_section = False

    for line in content.split('\n'):
        stripped = line.strip()

        # Detect tasks section
        if stripped.startswith('tasks:'):
            in_tasks_section = True
            continue

        if not in_tasks_section:
            continue

        # New task item
        if stripped.startswith('- id:'):
            if current_task and current_task.get('status', '').lower() not in COMPLETED_STATUSES:
                tasks.append(current_task)
            current_task = {'id': stripped.split(':', 1)[1].strip().strip('"\'') }
            continue

        # Task properties
        if current_task and ':' in stripped and not stripped.startswith('-'):
            key, value = stripped.split(':', 1)
            current_task[key.strip()] = value.strip().strip('"\'')

    # Don't forget the last task
    if current_task and current_task.get('status', '').lower() not in COMPLETED_STATUSES:
        tasks.append(current_task)

    return tasks


def build_task_xml(tasks: list[dict], claude_project_dir: str) -> str:
    """Build XML representation of in-progress tasks."""
    if not tasks:
        return ""

    xml_parts = ["<in_progress_tasks>"]
    for task in tasks:
        task_id = task.get('id', 'unknown')
        status = task.get('status', 'unknown')
        plan_path = task.get('plan_path', '')
        task_path = task.get('path', '')

        # Build absolute paths
        if plan_path and not plan_path.startswith('/'):
            plan_path = f"{claude_project_dir}/{plan_path}"
        if task_path and not task_path.startswith('/'):
            task_path = f"{claude_project_dir}/{task_path}"

        # Handle IDs with or without TASK- prefix
        id_part = task_id if task_id.startswith('TASK-') else f"TASK-{task_id}"

        xml_parts.append(f"<task_{task_id}>")
        xml_parts.append(f"  status: {status}")
        if task_path:
            xml_parts.append(f"  context: {task_path}{id_part}-context.md")
        if plan_path:
            xml_parts.append(f"  plan: {plan_path}")
        xml_parts.append(f"</task_{task_id}>")

    xml_parts.append("</in_progress_tasks>")
    return "\n".join(xml_parts)


# =============================================================================
# CODEX EXECUTOR HELPERS
# =============================================================================

CODEX_EXECUTOR_DEFAULTS = {
    'enabled': False,
    'wrapper_command': 'codex-wrapper',
    'coverage_threshold': 90,
    'timeout': 7200,
    'parallel_enabled': True,
    'session_resume': True,
    'fallback_to_claude': True,
}


def get_codex_config(base_dir: Path) -> dict:
    """Read codex_executor config section with defaults.

    Returns a dict with all codex_executor settings, using defaults
    for any missing values.
    """
    config = CODEX_EXECUTOR_DEFAULTS.copy()

    config_path = base_dir / MERIDIAN_CONFIG
    if not config_path.exists():
        return config

    try:
        content = config_path.read_text()

        # Check if codex_executor section exists
        if 'codex_executor:' not in content:
            return config

        # Parse codex_executor section
        codex_section = parse_yaml_dict(content, 'codex_executor')

        # enabled (boolean)
        if 'enabled' in codex_section:
            config['enabled'] = codex_section['enabled'].lower() in ('true', 'yes', 'on', '1')

        # wrapper_command (string)
        if 'wrapper_command' in codex_section:
            config['wrapper_command'] = codex_section['wrapper_command'].strip('"\'')

        # coverage_threshold (int)
        if 'coverage_threshold' in codex_section:
            try:
                config['coverage_threshold'] = int(codex_section['coverage_threshold'])
            except ValueError:
                pass

        # timeout (int)
        if 'timeout' in codex_section:
            try:
                config['timeout'] = int(codex_section['timeout'])
            except ValueError:
                pass

        # parallel_enabled (boolean)
        if 'parallel_enabled' in codex_section:
            config['parallel_enabled'] = codex_section['parallel_enabled'].lower() in ('true', 'yes', 'on', '1')

        # session_resume (boolean)
        if 'session_resume' in codex_section:
            config['session_resume'] = codex_section['session_resume'].lower() in ('true', 'yes', 'on', '1')

        # fallback_to_claude (boolean)
        if 'fallback_to_claude' in codex_section:
            config['fallback_to_claude'] = codex_section['fallback_to_claude'].lower() in ('true', 'yes', 'on', '1')

    except IOError:
        pass

    return config


def get_active_task(base_dir: Path) -> dict | None:
    """Get the first in_progress task from task-backlog.yaml.

    Returns task dict with keys: id, title, status, path, plan_path
    Returns None if no in_progress task found.
    """
    tasks = get_in_progress_tasks(base_dir)

    # Find first with status 'in_progress' specifically
    for task in tasks:
        if task.get('status', '').lower() == 'in_progress':
            return task

    return None


def get_last_session_id(base_dir: Path, task: dict | None) -> str | None:
    """Extract Last Session ID from task context file.

    Looks for line: "Last Session ID: <uuid>"
    Returns None if not found or task is None.
    """
    if not task:
        return None

    task_id = task.get('id', '')
    task_path = task.get('path', '')

    if not task_id or not task_path:
        return None

    # Build context file path
    # Handle IDs with or without TASK- prefix
    id_part = task_id if task_id.startswith('TASK-') else f"TASK-{task_id}"
    context_file = base_dir / task_path / f"{id_part}-context.md"

    if not context_file.exists():
        return None

    try:
        content = context_file.read_text()
        for line in content.split('\n'):
            if line.strip().startswith('Last Session ID:'):
                session_id = line.split(':', 1)[1].strip()
                if session_id:
                    return session_id
    except IOError:
        pass

    return None


def update_task_context_session(base_dir: Path, task: dict | None, session_id: str | None,
                                coverage: int | None = None, status: str = 'success') -> bool:
    """Update task context file with codex session info.

    Appends to Codex Sessions table or creates it if missing.
    Updates Last Session ID field.

    Returns True on success, False on failure.
    """
    if not task or not session_id:
        return False

    task_id = task.get('id', '')
    task_path = task.get('path', '')

    if not task_id or not task_path:
        return False

    # Build context file path
    id_part = task_id if task_id.startswith('TASK-') else f"TASK-{task_id}"
    context_file = base_dir / task_path / f"{id_part}-context.md"

    if not context_file.exists():
        return False

    try:
        from datetime import datetime, timezone
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        coverage_str = f"{coverage}%" if coverage is not None else "N/A"
        session_short = session_id[:12] + '...' if len(session_id) > 12 else session_id

        content = context_file.read_text()

        # Check if Codex Sessions section exists
        if '## Codex Sessions' not in content:
            # Create new section before References
            session_section = f"""
## Codex Sessions

| Time | SESSION_ID | Coverage | Status |
|------|------------|----------|--------|
| {timestamp} | {session_short} | {coverage_str} | {status} |

Last Session ID: {session_id}
"""
            # Insert before References section if it exists
            if '## References' in content:
                content = content.replace('## References', f'{session_section}\n## References')
            else:
                content += session_section
        else:
            # Add row to existing table and update Last Session ID
            lines = content.split('\n')
            new_lines = []
            in_sessions = False
            table_ended = False
            last_session_updated = False
            row_added = False

            for i, line in enumerate(lines):
                if '## Codex Sessions' in line:
                    in_sessions = True
                    new_lines.append(line)
                    continue

                if in_sessions and not table_ended:
                    if line.startswith('|'):
                        new_lines.append(line)
                        # Check if this is the last table row (not header/separator)
                        # by looking ahead to see if next line is not a table row
                        if i + 1 < len(lines):
                            next_line = lines[i + 1].strip()
                            if not next_line.startswith('|') and not row_added:
                                # This was the last data row, add new row after it
                                new_lines.append(f"| {timestamp} | {session_short} | {coverage_str} | {status} |")
                                row_added = True
                                table_ended = True
                        continue
                    else:
                        if not row_added:
                            # End of table reached without adding row
                            new_lines.append(f"| {timestamp} | {session_short} | {coverage_str} | {status} |")
                            row_added = True
                        table_ended = True

                if line.strip().startswith('Last Session ID:'):
                    new_lines.append(f"Last Session ID: {session_id}")
                    last_session_updated = True
                    continue

                new_lines.append(line)

            # If Last Session ID wasn't in the file, add it after the table
            if not last_session_updated:
                # Find end of Codex Sessions section and add Last Session ID
                final_lines = []
                for i, line in enumerate(new_lines):
                    final_lines.append(line)
                    if '## Codex Sessions' in line:
                        # Look for end of section (next ## or end of file)
                        j = i + 1
                        while j < len(new_lines):
                            if new_lines[j].startswith('## ') and '## Codex Sessions' not in new_lines[j]:
                                break
                            final_lines.append(new_lines[j])
                            j += 1
                        # Add Last Session ID before next section
                        final_lines.append('')
                        final_lines.append(f"Last Session ID: {session_id}")
                        final_lines.append('')
                        # Add remaining lines
                        final_lines.extend(new_lines[j:])
                        new_lines = final_lines
                        break

            content = '\n'.join(new_lines)

        context_file.write_text(content)
        return True

    except IOError:
        return False


# =============================================================================
# STACK CONFIG HELPERS (NEW)
# =============================================================================

STACK_DEFAULTS = {
    'frontend': 'nextjs-react',
    'backend': 'node-typescript',
    'native': 'none',
}


def get_stack_config(base_dir: Path) -> dict:
    """Read stack config section with defaults.

    Returns dict with frontend and backend stack choices.
    Defaults to nextjs-react/node-typescript for backward compatibility.
    """
    config = STACK_DEFAULTS.copy()

    config_path = base_dir / MERIDIAN_CONFIG
    if not config_path.exists():
        return config

    try:
        content = config_path.read_text()

        # Check if stack section exists
        if 'stack:' not in content:
            return config  # Return defaults (backward compatible)

        stack_section = parse_yaml_dict(content, 'stack')

        if 'frontend' in stack_section:
            frontend = stack_section['frontend'].strip('"\'')
            if frontend:  # Allow 'none' or empty to disable
                config['frontend'] = frontend

        if 'backend' in stack_section:
            backend = stack_section['backend'].strip('"\'')
            if backend:
                config['backend'] = backend

        if 'native' in stack_section:
            native = stack_section['native'].strip('"\'')
            if native:
                config['native'] = native

    except IOError:
        pass

    return config


def get_ai_codex_mode(base_dir: Path) -> bool:
    """Check if ai_codex_mode is enabled.

    Returns True if ai_codex_mode: true in config.yaml, False otherwise.
    """
    config_path = base_dir / MERIDIAN_CONFIG
    if not config_path.exists():
        return False

    try:
        content = config_path.read_text()
        mode = get_config_value(content, 'ai_codex_mode')
        return mode.lower() in ('true', 'yes', 'on', '1')
    except IOError:
        return False
