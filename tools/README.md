# tools

Maintenance scripts for the repository itself, not part of the program.

| File | Responsible for |
| --- | --- |
| `check_docs.py` | Mechanical checks of the documentation structure, area READMEs, and source file length; also run by the Claude Code stop hook in `../.claude/settings.json` |

Run: `python tools/check_docs.py` (exit 1 and a list of problems if any).
Its settings block at the top holds the project-specific paths and limits.
