# src/pyrtk/cmds/grep_cmd.py
from __future__ import annotations

import os
import re
from collections import defaultdict

_MAX_FILES = int(os.getenv("RTK_GREP_MAX_FILES", "15"))
_PREVIEW_LEN = int(os.getenv("RTK_GREP_PREVIEW_LEN", "80"))

# grep -n / rg format: filename:lineno:content (supports Windows paths and optional lineno)
_GREP_LINE_RE = re.compile(r"^((?:[a-zA-Z]:)?[^:\r\n]+):(?:(\d+):)?(.*)$")


def run(args: list[str], verbose: bool = False) -> None:
    """Proxy grep/rg - group matches by file with counts and one preview per file.

    Auto-selects rg over grep when available.
    Exit code 1 (no matches) is not treated as an error.
    """
    from ..core.dispatcher import run_cli_command

    run_cli_command("grep", args, verbose=verbose, allowed_exit_codes=(0, 1))


def _filter_grep(raw: str) -> str:
    """Group grep output by file. Shows match count + first preview per file."""
    if not raw.strip():
        return "no matches"

    by_file: dict[str, list[str]] = defaultdict(list)
    unmatched: list[str] = []
    has_strong_file_match = False

    for line in raw.splitlines():
        m = _GREP_LINE_RE.match(line)
        if m:
            filename = m.group(1)
            lineno = m.group(2)
            content = m.group(3)
            if lineno is None and not ("." in filename or "/" in filename or "\\" in filename):
                unmatched.append(line)
                continue
            if lineno is not None or "/" in filename or "\\" in filename:
                has_strong_file_match = True
            by_file[filename].append(content.strip()[:_PREVIEW_LEN])
        else:
            unmatched.append(line)

    # Single-file mode (no filename prefix)
    if not by_file or (unmatched and not has_strong_file_match):
        all_lines = [line for line in raw.splitlines() if line]
        total = len(all_lines)
        result = [f"{total} match(es)"]
        for line in all_lines[:5]:
            result.append(f"  {line}")
        if total > 5:
            result.append(f"  ... +{total - 5} more")
        return "\n".join(result)

    total_matches = sum(len(v) for v in by_file.values())
    result = [f"{total_matches} match(es) in {len(by_file)} file(s)"]

    for filename, matches in sorted(by_file.items(), key=lambda x: -len(x[1]))[:_MAX_FILES]:
        preview = matches[0] if matches else ""
        result.append(f"  {filename}: {len(matches)} - {preview}")

    if len(by_file) > _MAX_FILES:
        result.append(f"  ... +{len(by_file) - _MAX_FILES} more file(s)")

    return "\n".join(result)
