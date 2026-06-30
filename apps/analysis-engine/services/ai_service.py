import os
import hashlib
import json
from typing import Optional
from pathlib import Path
from sqlalchemy.orm import Session
from database.models import AiSummary, RepoInsightCache

def get_api_key() -> Optional[str]:
    return os.getenv("GEMINI_API_KEY")

def is_ai_available() -> bool:
    key = get_api_key()
    return bool(key and key.strip() and key != "your_gemini_api_key_here")

def get_ai_client(api_key: str):
    """Returns a client and a provider name ('openai' or 'gemini')."""
    if api_key.startswith("sk-"):
        from openai import OpenAI
        return OpenAI(api_key=api_key), "openai"
    else:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai.GenerativeModel('gemini-2.0-flash'), "gemini"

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
        client, provider = get_ai_client(get_api_key())
        
        if provider == "openai":
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}]
            )
            summary = response.choices[0].message.content.strip()
        else:
            response = client.generate_content(prompt)
            summary = response.text.strip()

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
    for n in graph_data.get('nodes', [])[:30]:  # limit for prompt size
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
        client, provider = get_ai_client(get_api_key())
        
        if provider == "openai":
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                response_format={ "type": "json_object" }
            )
            text = response.choices[0].message.content.strip()
        else:
            response = client.generate_content(prompt)
            text = response.text.strip()
            # Clean up potential markdown wrapping from Gemini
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
