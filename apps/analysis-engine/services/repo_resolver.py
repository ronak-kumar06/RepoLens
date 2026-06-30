"""Utility to resolve repository paths — supports both local paths and GitHub URLs."""
import os
import re
import tempfile
import subprocess
from pathlib import Path

# Persistent cache directory for cloned repos so we don't re-clone every time
CLONE_CACHE_DIR = os.path.join(tempfile.gettempdir(), "repolens_clones")
os.makedirs(CLONE_CACHE_DIR, exist_ok=True)


def is_github_url(path: str) -> bool:
    """Check if the given string looks like a GitHub URL."""
    return bool(re.match(r"https?://(www\.)?github\.com/", path.strip()))


def _url_to_dirname(url: str) -> str:
    """Convert a GitHub URL to a safe directory name."""
    # e.g. https://github.com/user/repo.git -> user__repo
    cleaned = url.strip().rstrip("/").removesuffix(".git")
    parts = cleaned.split("/")
    if len(parts) >= 2:
        return f"{parts[-2]}__{parts[-1]}"
    return parts[-1]


def resolve_repo_path(raw_path: str) -> str:
    """
    Given a raw path string (from user input):
      - If it's a GitHub URL → clone (or re-use cache) and return the local path.
      - Otherwise → treat it as a local filesystem path and return as-is.
    Raises ValueError on failure.
    """
    raw_path = raw_path.strip()

    if not is_github_url(raw_path):
        # Local path — just validate existence
        p = Path(raw_path)
        if not p.exists():
            raise ValueError(f"Path does not exist: {raw_path}")
        if not p.is_dir():
            raise ValueError(f"Path is not a directory: {raw_path}")
        return str(p.resolve())

    # ---- GitHub URL ----
    dirname = _url_to_dirname(raw_path)
    clone_dest = os.path.join(CLONE_CACHE_DIR, dirname)

    if os.path.isdir(clone_dest) and os.listdir(clone_dest):
        # Already cloned — pull latest
        try:
            subprocess.run(
                ["git", "-C", clone_dest, "pull", "--ff-only"],
                capture_output=True, timeout=60
            )
        except Exception:
            pass  # best-effort pull
        return clone_dest

    # Fresh clone
    git_url = raw_path.strip().rstrip("/")
    if not git_url.endswith(".git"):
        git_url += ".git"

    try:
        result = subprocess.run(
            ["git", "clone", "--depth", "1", git_url, clone_dest],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            raise ValueError(f"git clone failed: {result.stderr.strip()}")
    except subprocess.TimeoutExpired:
        raise ValueError("git clone timed out (>120s)")

    return clone_dest
