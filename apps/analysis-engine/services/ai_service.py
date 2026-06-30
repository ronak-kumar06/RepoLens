import os
import hashlib
import json
import httpx
from typing import Optional
from pathlib import Path
from sqlalchemy.orm import Session
from database.models import AiSummary, RepoInsightCache

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

def get_api_key() -> Optional[str]:
    return os.getenv("GEMINI_API_KEY")

def is_ai_available() -> bool:
    key = get_api_key()
    return bool(key and key.strip() and key != "your_gemini_api_key_here")

def call_gemini(prompt: str, api_key: str) -> str:
    """Call Google Gemini REST API directly, bypassing the deprecated SDK."""
    resp = httpx.post(
        GEMINI_API_URL,
        params={"key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}]
        },
        timeout=120.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()

def call_openai(prompt: str, api_key: str, model: str = "gpt-4o") -> str:
    """Call OpenAI chat completions API directly."""
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()

def call_openai_json(prompt: str, api_key: str, model: str = "gpt-4o-mini") -> str:
    """Call OpenAI chat completions API with JSON response format."""
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content.strip()

def generate_text(prompt: str) -> str:
    """Route to the correct AI provider based on the API key prefix."""
    api_key = get_api_key()
    if api_key.startswith("sk-"):
        return call_openai(prompt, api_key)
    else:
        return call_gemini(prompt, api_key)

def generate_json_text(prompt: str) -> str:
    """Route to the correct AI provider, requesting JSON output."""
    api_key = get_api_key()
    if api_key.startswith("sk-"):
        return call_openai_json(prompt, api_key)
    else:
        return call_gemini(prompt, api_key)

def hash_file(filepath: str) -> str:
    """Compute SHA256 hash of a file's contents."""
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return ""

def hash_repo(filepaths: list, sizes: list) -> str:
    """Compute a hash representing the repo state."""
    content = json.dumps(sorted(zip(filepaths, sizes)))
    return hashlib.sha256(content.encode()).hexdigest()

def explain_file(filepath: str, db: Session) -> dict:
    """Generate an AI explanation for a file, with caching."""
    if not is_ai_available():
        return {
            "summary": "",
            "cached": False,
            "ai_available": False,
            "error": "AI features are unavailable. Please set the API KEY in environment variables."
        }

    if not Path(filepath).exists():
        return {
            "summary": "",
            "cached": False,
            "ai_available": True,
            "error": f"File not found: {filepath}"
        }

    file_hash = hash_file(filepath)
    if not file_hash:
        return {
            "summary": "",
            "cached": False,
            "ai_available": True,
            "error": "Could not read file for hashing."
        }

    # Check cache
    cached = db.query(AiSummary).filter(
        AiSummary.filepath == filepath,
        AiSummary.file_hash == file_hash
    ).first()

    if cached:
        return {"summary": cached.summary, "cached": True, "ai_available": True, "error": None}

    # Read file content
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except Exception as e:
        return {"summary": "", "cached": False, "ai_available": True, "error": str(e)}

    # Truncate if very large
    if len(content) > 15000:
        content = content[:15000] + "\n... [truncated for analysis]"

    filename = Path(filepath).name

    prompt = f"""You are a senior software engineer doing a code review. Analyze this file and provide a clear explanation.

File: {filename}
Path: {filepath}

```
{content}
```

Provide exactly 5 bullet points covering:
1. Main responsibility of this file
2. Key functions or classes and what they do
3. External dependencies and what they're used for
4. How this file fits into the overall architecture
5. One concrete improvement suggestion

Format each bullet point starting with a dash (-). Be specific and technical but concise."""

    try:
        summary = generate_text(prompt)

        # Store in cache (upsert)
        existing = db.query(AiSummary).filter(AiSummary.filepath == filepath).first()
        if existing:
            existing.file_hash = file_hash
            existing.summary = summary
        else:
            db_record = AiSummary(filepath=filepath, file_hash=file_hash, summary=summary)
            db.add(db_record)
        db.commit()

        return {"summary": summary, "cached": False, "ai_available": True, "error": None}

    except Exception as e:
        return {"summary": "", "cached": False, "ai_available": True, "error": f"API error: {str(e)}"}

def explain_repository(repo_path: str, graph_data: dict, metrics: dict, db: Session) -> dict:
    """Generate repository-level architecture insights with caching."""
    if not is_ai_available():
        return {
            "architecture_summary": "",
            "key_modules": [],
            "insights": [],
            "risks": [],
            "suggestions": [],
            "cached": False,
            "ai_available": False,
            "error": "AI features are unavailable. Please set the API KEY in environment variables."
        }

    # Build repo hash from node filepaths and sizes
    filepaths = [n['filepath'] for n in graph_data.get('nodes', [])]
    sizes = [n.get('loc', 0) for n in graph_data.get('nodes', [])]
    repo_hash = hash_repo(filepaths, sizes)

    # Check cache
    cached = db.query(RepoInsightCache).filter(
        RepoInsightCache.repo_path == repo_path,
        RepoInsightCache.repo_hash == repo_hash
    ).first()

    if cached:
        return {
            "architecture_summary": cached.architecture_summary,
            "key_modules": json.loads(cached.key_modules),
            "insights": json.loads(cached.insights),
            "risks": json.loads(cached.risks),
            "suggestions": json.loads(cached.suggestions),
            "cached": True,
            "ai_available": True,
            "error": None
        }

    # Build prompt
    nodes_summary = []
    for n in graph_data.get('nodes', [])[:30]:
        nodes_summary.append(f"- {n['label']} ({n['type']}, {n['loc']} LOC, complexity: {n['complexity']})")
    
    edges_summary = []
    node_labels = {n['id']: n['label'] for n in graph_data.get('nodes', [])}
    for e in graph_data.get('edges', [])[:30]:
        src = node_labels.get(e['source'], e['source'])
        tgt = node_labels.get(e['target'], e['target'])
        edges_summary.append(f"- {src} → {tgt}")

    prompt = f"""You are a senior software architect analyzing a repository.

Repository: {repo_path}
Total Files: {metrics.get('total_files', 0)}
Total LOC: {metrics.get('total_loc', 0)}
Average Complexity: {metrics.get('avg_complexity', 0)}
Total Dependencies: {metrics.get('total_dependencies', 0)}
Circular Dependencies: {len(graph_data.get('circular_dependencies', []))}

Key Files:
{chr(10).join(nodes_summary[:20])}

Dependency Relationships:
{chr(10).join(edges_summary[:20])}

Provide a JSON response (no markdown, just raw JSON) with this exact structure:
{{
  "architecture_summary": "2-3 sentence overview of the architecture",
  "key_modules": ["module1 description", "module2 description", "module3 description"],
  "insights": ["insight1", "insight2", "insight3"],
  "risks": ["risk1", "risk2"],
  "suggestions": ["suggestion1", "suggestion2", "suggestion3"]
}}"""

    try:
        text = generate_json_text(prompt)
        
        # Clean up potential markdown wrapping
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
        text = text.strip()
        
        result = json.loads(text)

        # Store in cache
        existing = db.query(RepoInsightCache).filter(
            RepoInsightCache.repo_path == repo_path
        ).first()
        if existing:
            existing.repo_hash = repo_hash
            existing.architecture_summary = result.get('architecture_summary', '')
            existing.key_modules = json.dumps(result.get('key_modules', []))
            existing.insights = json.dumps(result.get('insights', []))
            existing.risks = json.dumps(result.get('risks', []))
            existing.suggestions = json.dumps(result.get('suggestions', []))
        else:
            db_record = RepoInsightCache(
                repo_path=repo_path,
                repo_hash=repo_hash,
                architecture_summary=result.get('architecture_summary', ''),
                key_modules=json.dumps(result.get('key_modules', [])),
                insights=json.dumps(result.get('insights', [])),
                risks=json.dumps(result.get('risks', [])),
                suggestions=json.dumps(result.get('suggestions', []))
            )
            db.add(db_record)
        db.commit()

        return {
            "architecture_summary": result.get('architecture_summary', ''),
            "key_modules": result.get('key_modules', []),
            "insights": result.get('insights', []),
            "risks": result.get('risks', []),
            "suggestions": result.get('suggestions', []),
            "cached": False,
            "ai_available": True,
            "error": None
        }

    except json.JSONDecodeError:
        return {
            "architecture_summary": text[:500] if 'text' in locals() else '',
            "key_modules": [],
            "insights": [],
            "risks": [],
            "suggestions": [],
            "cached": False,
            "ai_available": True,
            "error": "Failed to parse AI response as JSON."
        }
    except Exception as e:
        return {
            "architecture_summary": "",
            "key_modules": [],
            "insights": [],
            "risks": [],
            "suggestions": [],
            "cached": False,
            "ai_available": True,
            "error": f"API error: {str(e)}"
        }
