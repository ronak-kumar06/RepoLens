import re
import os
from pathlib import Path
from typing import List, Optional

# Python import patterns
PY_IMPORT_RE = re.compile(r'^import\s+([\w\.]+)', re.MULTILINE)
PY_FROM_RE = re.compile(r'^from\s+([\w\.]+)\s+import', re.MULTILINE)

# JavaScript/TypeScript import patterns
JS_IMPORT_RE = re.compile(r'''import\s+(?:[\s\S]*?from\s+)?['"]([^'"]+)['"]''', re.MULTILINE)
JS_REQUIRE_RE = re.compile(r'''require\s*\(\s*['"]([^'"]+)['"]\s*\)''', re.MULTILINE)

# C/C++ include patterns
C_INCLUDE_RE = re.compile(r'^#include\s+[<"]([^>"]+)[>"]', re.MULTILINE)

def read_file_content(filepath: str) -> Optional[str]:
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception:
        return None

def extract_python_imports(content: str) -> List[str]:
    imports = []
    for match in PY_IMPORT_RE.finditer(content):
        imports.append(match.group(1).split('.')[0])
    for match in PY_FROM_RE.finditer(content):
        module = match.group(1)
        if module.startswith('.'):
            imports.append(module)  # relative import
        else:
            imports.append(module.split('.')[0])
    return list(set(imports))

def extract_js_imports(content: str) -> List[str]:
    imports = []
    for match in JS_IMPORT_RE.finditer(content):
        imports.append(match.group(1))
    for match in JS_REQUIRE_RE.finditer(content):
        imports.append(match.group(1))
    return list(set(imports))

def extract_c_imports(content: str) -> List[str]:
    imports = []
    for match in C_INCLUDE_RE.finditer(content):
        imports.append(match.group(1))
    return list(set(imports))

def extract_dependencies(filepath: str) -> List[str]:
    """Extract import/dependency strings from a source file."""
    ext = Path(filepath).suffix.lower()
    content = read_file_content(filepath)
    if content is None:
        return []

    if ext == '.py':
        return extract_python_imports(content)
    elif ext in {'.js', '.jsx', '.ts', '.tsx'}:
        return extract_js_imports(content)
    elif ext in {'.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx'}:
        return extract_c_imports(content)
    return []

def resolve_relative_import(source_filepath: str, import_path: str, all_filepaths: List[str]) -> Optional[str]:
    """
    Try to resolve a relative import path to an actual file in the repo.
    Returns the resolved filepath if found, None otherwise.
    """
    source_dir = Path(source_filepath).parent
    # Normalize the import path
    import_path = import_path.replace('/', os.sep).replace('\\', os.sep)
    
    # Try common extensions
    candidate_bases = [
        source_dir / import_path,
        source_dir / (import_path + '.py'),
        source_dir / (import_path + '.js'),
        source_dir / (import_path + '.ts'),
        source_dir / (import_path + '.tsx'),
        source_dir / (import_path + '/index.ts'),
        source_dir / (import_path + '/index.tsx'),
        source_dir / (import_path + '/index.js'),
    ]

    all_filepaths_set = set(str(Path(fp).resolve()) for fp in all_filepaths)
    
    for candidate in candidate_bases:
        resolved = str(candidate.resolve())
        if resolved in all_filepaths_set:
            return resolved
    
    return None
