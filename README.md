# 🔭 RepoLens — Repository Structure Analysis & Visualization System

> **Transform any repository into an interactive visual knowledge graph.**  
> Analyze dependencies, measure complexity, visualize architecture, and get AI-powered explanations — all in one tool.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB.svg)](https://www.python.org/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-000000.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688.svg)](https://fastapi.tiangolo.com/)

---

## 📌 Problem Statement

Developers struggle when joining existing projects because:

- Folder structures grow large and confusing
- File dependencies are hidden and implicit
- Architecture is hard to understand without a guide
- Reading unfamiliar code takes significant time
- Complexity hotspots are impossible to spot at a glance

Traditional file explorers show **what** files exist. RepoLens shows **how** they interact.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🗺️ **Dependency Graph** | Interactive React Flow canvas showing all file relationships |
| 📊 **Code Metrics** | LOC, function count, class count, import count per file |
| 🔥 **Complexity Heatmap** | Files ranked by cyclomatic complexity with visual bars |
| 🤖 **AI Explanations** | Gemini-powered summaries for any file in plain English |
| 🏗️ **Architecture Insights** | Repository-level analysis: patterns, risks, suggestions |
| 💯 **Health Score** | Weighted 0–100 score with circular dependency detection |
| 🔄 **Smart Caching** | SHA256-based AI response cache to reduce API costs |
| 🎯 **Orphan Detection** | Find files with no connections (dead modules) |
| 🌀 **Circular Dependency Detection** | Highlight import cycles using NetworkX |
| 🔍 **Search & Filter** | Real-time node highlighting by filename |
| 📐 **Layout Toggle** | Force-directed ↔ Hierarchical layout with session persistence |
| 📋 **Recent History** | Quick-access dropdown for recently analyzed repos |

---

## 🏛️ Architecture

```
User
  │
  ▼
┌─────────────────────────────────────┐
│       Next.js 14 Frontend           │
│   TypeScript · Tailwind · React Flow│
│   Zustand Store · Force/Hierarchical│
│           Layout Engine             │
└──────────────┬──────────────────────┘
               │ REST API (HTTP)
               ▼
┌─────────────────────────────────────┐
│      FastAPI Analysis Engine        │
│            Python 3.11              │
├──────────────┬──────────────────────┤
│  Repository  │  Dependency   │  Metrics   │
│   Scanner    │  Extractor    │  Engine    │
│              │               │            │
│  .py .js .ts │ import/require│ LOC/Cyclo  │
│  .c .cpp .h  │ #include      │ complexity │
├──────────────┴───────────────┴────────────┤
│         Graph Builder (NetworkX)          │
│   Nodes · Edges · Cycles · Orphans        │
├───────────────────────────────────────────┤
│              AI Service                   │
│   Gemini 2.0 Flash · SHA256 Cache         │
├───────────────────────────────────────────┤
│           SQLite (SQLAlchemy)             │
│  AiSummary · RepoInsightCache tables      │
└───────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
RepoLens/
├── apps/
│   ├── frontend/                   # Next.js 14 App Router
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx            # Landing page
│   │   │   ├── globals.css
│   │   │   └── dashboard/
│   │   │       └── page.tsx        # Main dashboard
│   │   ├── components/
│   │   │   ├── ui/                 # Button, Badge, Card, Skeleton, Tooltip
│   │   │   ├── graph/              # DependencyGraph, FileNode, Controls, Legend
│   │   │   ├── panels/             # FileDetails, AIExplain, RepoInsights, HealthScore
│   │   │   ├── dashboard/          # MetricsOverview, ComplexityHeatmap, RepoSelector
│   │   │   └── layout/             # Navbar, Sidebar
│   │   ├── store/
│   │   │   └── repoStore.ts        # Zustand global state
│   │   ├── lib/
│   │   │   ├── api.ts              # Typed API client
│   │   │   ├── graphLayout.ts      # Force + hierarchical layout
│   │   │   └── utils.ts            # Utilities
│   │   └── types/
│   │       └── index.ts            # TypeScript interfaces
│   │
│   └── analysis-engine/            # FastAPI backend
│       ├── main.py                 # App entry point
│       ├── database/               # SQLAlchemy models + connection
│       ├── routers/                # health, repository, ai
│       ├── services/               # scanner, extractor, metrics, graph, ai, health_score
│       └── schemas/                # Pydantic request/response models
│
├── shared/
│   ├── types/index.ts              # Shared TypeScript types
│   ├── constants/index.ts          # Shared constants
│   └── schemas/api-contracts.json  # API documentation
│
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **npm** or **yarn**

### 1. Clone the Repository

```bash
git clone https://github.com/ronak-kumar06/RepoLens.git
cd RepoLens
```

### 2. Backend Setup

```bash
cd apps/analysis-engine

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Frontend Setup

```bash
cd apps/frontend
npm install

# Configure environment
cp .env.local.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8000 (already set)
```

### 4. Run Development Servers

**Terminal 1 — Backend:**
```bash
cd apps/analysis-engine
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd apps/frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## ⚙️ Environment Variables

### Backend (`apps/analysis-engine/.env`)

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Optional | Google Gemini API key. Get one at [aistudio.google.com](https://aistudio.google.com/app/apikey). Without this, AI features show a friendly unavailable message — all other features work normally. |
| `DATABASE_URL` | Optional | SQLite database path. Default: `sqlite:///./repolens.db` |

### Frontend (`apps/frontend/.env.local`)

| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | Required | Backend URL. Default: `http://localhost:8000` |

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check + AI availability |
| `POST` | `/repository/analyze` | Scan repo → return graph nodes + edges |
| `GET` | `/repository/metrics` | Return aggregate repository metrics |
| `POST` | `/ai/explain-file` | AI explanation for a single file (cached) |
| `POST` | `/ai/explain-repository` | AI architecture insights (cached) |

Full contract documentation: [`shared/schemas/api-contracts.json`](shared/schemas/api-contracts.json)

Interactive docs (when backend is running): [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🌐 Deployment

### Frontend → Vercel

```bash
# In apps/frontend/
vercel --prod
# Set NEXT_PUBLIC_API_URL to your Railway backend URL
```

### Backend → Railway

1. Connect your GitHub repo to [Railway](https://railway.app)
2. Set root directory to `apps/analysis-engine`
3. Add environment variables: `GEMINI_API_KEY`, `DATABASE_URL`
4. Railway auto-detects FastAPI via `requirements.txt`

Or create `apps/analysis-engine/Procfile`:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend Framework | Next.js 14 (App Router) |
| UI Language | TypeScript |
| Styling | Tailwind CSS |
| Graph Visualization | React Flow (@xyflow/react) |
| State Management | Zustand |
| Backend Framework | FastAPI |
| Backend Language | Python 3.11 |
| AI Model | Gemini 2.0 Flash |
| Database | SQLite via SQLAlchemy |
| Graph Analysis | NetworkX |
| Code Parsing | Regex AST extraction |

---

## 📸 Screenshots

> *(Run the application and add screenshots here)*

- Landing Page with animated gradient hero
- Dashboard — Dependency Graph view
- Dashboard — Complexity Heatmap view
- Dashboard — AI Repository Insights view
- File Details Panel with AI Explanation

---

## 🤝 Contributing

1. Fork the repo
2. Create your feature branch: `git checkout -b feat/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push to the branch: `git push origin feat/amazing-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

Inspired by [Sourcegraph](https://sourcegraph.com/), [CodeSee](https://www.codesee.io/), [Dependency Cruiser](https://github.com/sverweij/dependency-cruiser), and [VS Code](https://code.visualstudio.com/).
