import re
from typing import List, Optional
from collections import Counter
from schemas.repository import FileInfo, FileMetrics, RepoMetrics

# Patterns for function detection per language
PY_FUNC_RE = re.compile(r'^\s*(?:async\s+)?def\s+\w+', re.MULTILINE)
PY_CLASS_RE = re.compile(r'^\s*class\s+\w+', re.MULTILINE)
PY_BRANCH_RE = re.compile(r'\b(if|elif|else|for|while|try|except|finally|and|or|with)\b')

JS_FUNC_RE = re.compile(
    r'(?:function\s+\w+|const\s+\w+\s*=\s*(?:async\s*)?\(|=>|\w+\s*:\s*(?:async\s*)?function)',
    re.MULTILINE
)
JS_CLASS_RE = re.compile(r'\bclass\s+\w+', re.MULTILINE)
JS_BRANCH_RE = re.compile(r'\b(if|else|for|while|switch|case|catch|&&|\|\|)\b')

C_FUNC_RE = re.compile(r'^[\w\s\*]+\s+(\w+)\s*\([^;]*\)\s*\{', re.MULTILINE)
C_CLASS_RE = re.compile(r'\b(?:class|struct)\s+\w+', re.MULTILINE)
C_BRANCH_RE = re.compile(r'\b(if|else|for|while|switch|case|catch)\b')

def read_file_content(filepath: str) -> Optional[str]:
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception:
        return None

def calculate_cyclomatic_complexity(content: str, ext: str) -> float:
    """Calculate cyclomatic complexity as branching point count + 1."""
    if ext == '.py':
        branches = len(PY_BRANCH_RE.findall(content))
    elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
        branches = len(JS_BRANCH_RE.findall(content))
    elif ext in {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'}:
        branches = len(C_BRANCH_RE.findall(content))
    else:
        branches = 0
    # Normalize by dividing by LOC to get a per-line density, then scale
    loc = max(len([l for l in content.splitlines() if l.strip()]), 1)
    # Simplified: complexity = 1 + branches, normalized to 0-100 scale
    raw = 1 + branches
    # Cap at 100 for display purposes
    return min(round((raw / max(loc, 1)) * 100, 2), 100.0)

def count_functions(content: str, ext: str) -> int:
    if ext == '.py':
        return len(PY_FUNC_RE.findall(content))
    elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
        return len(JS_FUNC_RE.findall(content))
    elif ext in {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'}:
        return len(C_FUNC_RE.findall(content))
    return 0

def count_classes(content: str, ext: str) -> int:
    if ext == '.py':
        return len(PY_CLASS_RE.findall(content))
    elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
        return len(JS_CLASS_RE.findall(content))
    elif ext in {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'}:
        return len(C_CLASS_RE.findall(content))
    return 0

def count_imports(content: str, ext: str) -> int:
    if ext == '.py':
        return len(re.findall(r'^\s*(?:import|from)\s+', content, re.MULTILINE))
    elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
        return len(re.findall(r'^\s*import\s+|require\s*\(', content, re.MULTILINE))
    elif ext in {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'}:
        return len(re.findall(r'^#include\s+', content, re.MULTILINE))
    return 0

def calculate_file_metrics(file_info: FileInfo) -> FileMetrics:
    ext = file_info.extension.lower()
    content = read_file_content(file_info.filepath)
    
    if content is None:
        return FileMetrics(
            filepath=file_info.filepath,
            filename=file_info.filename,
            lines_of_code=file_info.lines_of_code,
            num_functions=0,
            num_classes=0,
            num_imports=0,
            cyclomatic_complexity=0.0
        )

    return FileMetrics(
        filepath=file_info.filepath,
        filename=file_info.filename,
        lines_of_code=file_info.lines_of_code,
        num_functions=count_functions(content, ext),
        num_classes=count_classes(content, ext),
        num_imports=count_imports(content, ext),
        cyclomatic_complexity=calculate_cyclomatic_complexity(content, ext)
    )

def calculate_repo_metrics(
    file_infos: List[FileInfo],
    file_metrics: List[FileMetrics],
    edges: list
) -> RepoMetrics:
    if not file_infos:
        return RepoMetrics(
            total_files=0, total_loc=0, total_dependencies=0,
            largest_file="", largest_file_loc=0,
            most_connected_file="", most_connected_count=0,
            avg_complexity=0.0, max_complexity=0.0,
            hotspots=[], language_breakdown={},
            total_functions=0, total_classes=0
        )

    total_loc = sum(f.lines_of_code for f in file_infos)
    largest = max(file_infos, key=lambda f: f.lines_of_code)
    
    # Count edge connections per node
    connection_count: Counter = Counter()
    for edge in edges:
        connection_count[edge.source] += 1
        connection_count[edge.target] += 1
    
    most_connected_id = connection_count.most_common(1)[0][0] if connection_count else ""
    most_connected_count = connection_count.most_common(1)[0][1] if connection_count else 0
    
    # Find filename for most connected
    most_connected_file = most_connected_id
    for fi in file_infos:
        if fi.filepath == most_connected_id:
            most_connected_file = fi.filename
            break

    complexities = [m.cyclomatic_complexity for m in file_metrics]
    avg_complexity = round(sum(complexities) / len(complexities), 2) if complexities else 0.0
    max_complexity = round(max(complexities), 2) if complexities else 0.0

    # Top 5 hotspots by complexity
    sorted_metrics = sorted(file_metrics, key=lambda m: m.cyclomatic_complexity, reverse=True)
    hotspots = sorted_metrics[:5]

    # Language breakdown
    lang_count: Counter = Counter()
    ext_to_lang = {
        '.py': 'Python', '.js': 'JavaScript', '.jsx': 'JavaScript',
        '.ts': 'TypeScript', '.tsx': 'TypeScript',
        '.c': 'C', '.h': 'C', '.cpp': 'C++', '.cc': 'C++',
        '.cxx': 'C++', '.hpp': 'C++', '.hxx': 'C++'
    }
    for fi in file_infos:
        lang = ext_to_lang.get(fi.extension.lower(), 'Other')
        lang_count[lang] += 1

    return RepoMetrics(
        total_files=len(file_infos),
        total_loc=total_loc,
        total_dependencies=len(edges),
        largest_file=largest.filename,
        largest_file_loc=largest.lines_of_code,
        most_connected_file=most_connected_file,
        most_connected_count=most_connected_count,
        avg_complexity=avg_complexity,
        max_complexity=max_complexity,
        hotspots=hotspots,
        language_breakdown=dict(lang_count),
        total_functions=sum(m.num_functions for m in file_metrics),
        total_classes=sum(m.num_classes for m in file_metrics)
    )
