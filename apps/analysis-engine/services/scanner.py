import os
from pathlib import Path
from datetime import datetime
from typing import List
from schemas.repository import FileInfo

SUPPORTED_EXTENSIONS = {
    '.py', '.js', '.ts', '.tsx', '.jsx',
    '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'
}

IGNORED_DIRS = {
    'node_modules', '.git', 'dist', 'build', '__pycache__',
    '.next', 'venv', '.venv', 'env', '.env', 'coverage',
    '.pytest_cache', '.mypy_cache', 'target', 'out',
    '.turbo', '.cache', 'vendor', 'third_party', 'bower_components'
}


def count_lines(filepath: str) -> int:
    """Count non-empty lines in a file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return sum(1 for line in f if line.strip())
    except Exception:
        return 0


def scan_repository(repo_path: str) -> List[FileInfo]:
    """Recursively scan a repository and return file information."""
    path = Path(repo_path)
    if not path.exists():
        raise ValueError(f"Path does not exist: {repo_path}")
    if not path.is_dir():
        raise ValueError(f"Path is not a directory: {repo_path}")

    files: List[FileInfo] = []

    for root, dirs, filenames in os.walk(repo_path):
        # Filter ignored directories in-place to prevent recursion into them
        dirs[:] = [
            d for d in dirs
            if d not in IGNORED_DIRS and not d.startswith('.')
        ]

        for filename in filenames:
            ext = Path(filename).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue

            filepath = os.path.join(root, filename)
            try:
                stat = os.stat(filepath)
                modified = datetime.fromtimestamp(stat.st_mtime).isoformat()
                loc = count_lines(filepath)

                files.append(FileInfo(
                    filename=filename,
                    filepath=filepath,
                    extension=ext,
                    lines_of_code=loc,
                    size_bytes=stat.st_size,
                    modified_date=modified
                ))
            except (OSError, PermissionError):
                continue

    return files
