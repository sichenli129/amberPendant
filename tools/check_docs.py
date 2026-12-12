"""Mechanical checks for the vibe-foundation documentation structure.

Usage:
    python tools/check_docs.py          Print problems; exit 1 if any.
    python tools/check_docs.py --hook   Claude Code Stop hook: exit 2 with the
                                        problems on stderr so the agent fixes
                                        them before finishing.

Adjust the settings block to fit the project. Standard library only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# --- Settings ----------------------------------------------------------------

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CURRENT_VERSION.md",
    "CURRENT_WORKING_STATUS.md",
    "docs/README.md",
    "docs/architecture.md",
    "docs/operations.md",
    "docs/testing.md",
    "docs/design/README.md",
    "docs/decisions/README.md",
]

# Globs for directories whose direct subdirectories are modules. Each module
# that contains code must have a README.md. Example: "src/*" means every
# src/<package>/<module>/ is a module.
MODULE_PARENTS = ["src/*"]
CODE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".cs",
                 ".ino", ".c", ".cpp", ".h", ".hpp"}  # firmware too

STATUS_FILE = "CURRENT_WORKING_STATUS.md"
STATUS_MAX_LINES = 60

# Words that mean implementation status. Only CURRENT_VERSION.md may use them;
# module READMEs must link there instead.
STATUS_WORDS = re.compile(
    r"\b(not yet implemented|not implemented|implemented|placeholder|stubbed|"
    r"work in progress|coming soon|TODO)\b",
    re.IGNORECASE,
)

# Directories never scanned.
SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "dist", "build", "data",
    "templates",
}

# Root-level files that do not need a row in the README documentation map.
MAP_EXEMPT = {"README.md", "LICENSE", "LICENSE.md", "CHANGELOG.md"}

# Paths created at runtime; documents may mention them before they exist.
RUNTIME_PATH_PREFIXES = ("data/", "config/mcp_servers.json")  # the latter is user-created, gitignored

# Directories that need a README.md (agents follow the root navigation map).
README_DIR_GLOBS = ["*", "src/*"]
README_DIR_EXEMPT = {"src"}
# Source files longer than this are reported; split by responsibility.
MAX_SOURCE_LINES = 300
SIZE_EXEMPT: set[str] = set()          # e.g. generated files, as "path/to/file.py"
# Files of the vibe-foundation repository itself; they never belong in a project.
FOUNDATION_ONLY = ["project-template", "user-level", "LESSONS.md"]

# A line containing this marker is skipped by the path check.
IGNORE_MARKER = "check-docs: ignore"

# --- Checks ------------------------------------------------------------------

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODE_SPAN = re.compile(r"`([^`\n]+)`")
PLACEHOLDER_CHARS = set("{}<>*~$ |")
LAST_UPDATED = re.compile(r"^Last updated: \d{4}-\d{2}-\d{2}\s*$", re.MULTILINE)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def markdown_files() -> list[Path]:
    found = []
    for path in ROOT.rglob("*.md"):
        parts = path.relative_to(ROOT).parts
        if any(part in SKIP_DIRS for part in parts[:-1]):
            continue
        found.append(path)
    return sorted(found)


def prose_lines(text: str):
    """Yield (line_number, line) outside fenced code blocks."""
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield number, line


def looks_like_path(token: str) -> bool:
    if any(char in PLACEHOLDER_CHARS for char in token):
        return False
    if "://" in token or token.startswith(("-", "@", "#", "/")):
        return False
    if token.startswith(RUNTIME_PATH_PREFIXES):
        return False
    return "/" in token or token.endswith(".md")


def path_exists(token: str, source: Path) -> bool:
    token = re.sub(r"(#.*|:\d+)$", "", token)
    if not token:
        return True
    return (source.parent / token).exists() or (ROOT / token).exists()


def check_required() -> list[str]:
    return [f"Missing required file: {name}" for name in REQUIRED_FILES
            if not (ROOT / name).exists()] + [
        f"{name} is part of the vibe-foundation repository, not a project; remove it"
        for name in FOUNDATION_ONLY if (ROOT / name).exists()]


def check_paths_and_placeholders(files: list[Path]) -> list[str]:
    problems = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            if "{{" in line:
                problems.append(f"{rel(path)}:{number}: unfilled template placeholder")
        for number, line in prose_lines(text):
            where = f"{rel(path)}:{number}"
            if IGNORE_MARKER in line:
                continue
            for target in LINK.findall(line):
                if "://" in target or target.startswith(("#", "mailto:")):
                    continue
                if not path_exists(target, path):
                    problems.append(f"{where}: link to missing path {target}")
            for token in CODE_SPAN.findall(line):
                if looks_like_path(token) and not path_exists(token, path):
                    problems.append(f"{where}: mentions missing path `{token}`")
    return problems


def is_module_readme(path: Path) -> bool:
    parts = path.relative_to(ROOT).parts
    return path.name == "README.md" and len(parts) > 1 and parts[0] not in {"docs", ".claude"}


def check_status_words(files: list[Path]) -> list[str]:
    problems = []
    for path in filter(is_module_readme, files):
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in prose_lines(text):
            match = STATUS_WORDS.search(line)
            if match:
                problems.append(
                    f"{rel(path)}:{number}: status word '{match.group(0)}' in a "
                    "module README; implementation status belongs only in "
                    "CURRENT_VERSION.md"
                )
    return problems


def contains_code(directory: Path) -> bool:
    return any(
        file.suffix in CODE_SUFFIXES
        and not any(part in SKIP_DIRS for part in file.relative_to(directory).parts)
        for file in directory.rglob("*")
    )


def check_module_readmes() -> list[str]:
    problems = []
    for pattern in MODULE_PARENTS:
        for parent in ROOT.glob(pattern):
            if not parent.is_dir():
                continue
            for module in sorted(parent.iterdir()):
                if (not module.is_dir() or module.name.startswith((".", "_"))
                        or module.name in SKIP_DIRS):
                    continue
                if contains_code(module) and not (module / "README.md").exists():
                    problems.append(
                        f"Module {rel(module)}/ has no README.md "
                        "(copy templates/module-README.md)"
                    )
    return problems


def check_status_file() -> list[str]:
    path = ROOT / STATUS_FILE
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = []
    lines = len(text.splitlines())
    if lines > STATUS_MAX_LINES:
        problems.append(
            f"{STATUS_FILE} has {lines} lines (limit {STATUS_MAX_LINES}); it is "
            "a handoff, not a history"
        )
    if not LAST_UPDATED.search(text):
        problems.append(f"{STATUS_FILE} needs a 'Last updated: YYYY-MM-DD' line")
    return problems


def check_map() -> list[str]:
    """Root files must be in README.md; docs/ entries in docs/README.md."""
    def missing(readme: Path, entries: list[str]) -> list[str]:
        text = readme.read_text(encoding="utf-8", errors="replace") if readme.exists() else ""
        return [f"{rel(readme)} map does not mention {e}" for e in sorted(entries) if e not in text]
    root = [p.name for p in ROOT.iterdir()
            if p.is_file() and p.suffix in {".md", ".txt"} and p.name not in MAP_EXEMPT]
    docs = ROOT / "docs"
    inner = [p.name + ("/" if p.is_dir() else "") for p in docs.iterdir()
             if p.name not in MAP_EXEMPT] if docs.is_dir() else []
    return missing(ROOT / "README.md", root) + missing(docs / "README.md", inner)


def check_dir_readmes_and_sizes() -> list[str]:
    problems = []
    for pattern in README_DIR_GLOBS:
        for d in sorted(ROOT.glob(pattern)):
            if (d.is_dir() and not d.name.startswith((".", "_")) and d.name not in SKIP_DIRS
                    and not d.name.endswith(".egg-info") and rel(d) not in README_DIR_EXEMPT
                    and not (d / "README.md").exists()):
                problems.append(f"Directory {rel(d)}/ has no README.md")
    for f in ROOT.rglob("*"):
        if (f.suffix in CODE_SUFFIXES and f.is_file() and rel(f) not in SIZE_EXEMPT
                and not any(part in SKIP_DIRS for part in f.relative_to(ROOT).parts)):
            n = len(f.read_text(encoding="utf-8", errors="replace").splitlines())
            if n > MAX_SOURCE_LINES:
                problems.append(f"{rel(f)}: {n} lines > {MAX_SOURCE_LINES}; split by responsibility")
    return problems


def run_checks() -> list[str]:
    files = markdown_files()
    return (
        check_required()
        + check_paths_and_placeholders(files)
        + check_status_words(files)
        + check_module_readmes()
        + check_status_file()
        + check_map()
        + check_dir_readmes_and_sizes()
    )


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")

    hook = "--hook" in sys.argv[1:]
    already_retried = False
    if hook:
        try:
            already_retried = bool(json.loads(sys.stdin.read() or "{}").get("stop_hook_active"))
        except json.JSONDecodeError:
            pass

    problems = run_checks()
    if not problems:
        if not hook:
            print("Documentation structure OK.")
        return 0

    report = "\n".join(f"- {problem}" for problem in problems)
    if not hook:
        print(f"Documentation check found {len(problems)} problem(s):\n{report}")
        return 1
    if already_retried:
        # The agent already had one chance; do not trap it in a loop.
        return 0
    print(
        "Documentation check failed. Fix these before finishing, or tell the "
        f"user why they should stay:\n{report}",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
