# 🔍 RepoLens

![RepoLens Preview](https://via.placeholder.com/1200x600/0F172A/3B82F6?text=RepoLens:+Visual+Architecture+Graph)

**RepoLens** is a powerful Repository Structure Analysis and Visualisation System. It automatically scans local codebases, extracts dependency relationships, calculates code metrics, visualizes architecture via interactive graphs, and provides AI-powered explanations using Gemini 2.0 Flash.

Built for developers navigating unfamiliar codebases, large monorepos, and tech debt.

---

## ✨ Features

- 🕸️ **Interactive Dependency Graph:** Force-directed node graph visualizing internal imports and circular dependencies.
- 📊 **Code Health Metrics:** Instant calculation of Cyclomatic Complexity, Lines of Code (LOC), Coupling, and overall Repo Health Score.
- 🤖 **AI-Powered Code Review:** Get file-level explanations and whole-repo architectural insights using Google's Gemini 2.0 Flash API.
- 🎨 **Complexity Heatmap:** A tabular, filterable view to identify hotspots, tech debt, and large files.
- ⚡ **Multi-Language Support:** Analyzes Python, JavaScript, TypeScript, and C/C++ repositories out of the box.

---

## 🛠️ Tech Stack

### Frontend (Dashboard & Visualization)
- **Framework:** Next.js 14 (App Router)
- **Styling:** Tailwind CSS, Glassmorphism design system
- **Graphing:** `@xyflow/react` (React Flow) with `d3` force physics
- **State Management:** Zustand
- **Icons:** Lucide React

### Backend (Analysis Engine)
- **Framework:** FastAPI (Python)
- **Graph Processing:** NetworkX
- **Database/Caching:** SQLite + SQLAlchemy (SHA-256 caching for AI calls)
- **AI Integration:** Google Generative AI (`gemini-2.0-flash`)

---

## 🚀 Local Setup

### 1. Backend Engine

1. Navigate to the backend directory:
   ```bash
   cd apps/analysis-engine
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Set up your environment variables:
   Copy `.env.example` to `.env` and add your Gemini API Key.
   ```bash
   cp .env.example .env
   # Edit .env and insert your GEMINI_API_KEY
   ```
4. Run the API server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### 2. Frontend Application

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd apps/frontend
   ```
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
4. Open your browser to `http://localhost:3000`.

---

## 🌍 Deployment

### Deploying the Backend (e.g., Railway / Render)
1. Ensure the `requirements.txt` is updated.
2. The `main.py` is configured to bind to `0.0.0.0` automatically when deployed via standard platforms.
3. Add the `GEMINI_API_KEY` to the Environment Variables in your hosting provider's dashboard.
4. Set the startup command to: `uvicorn main:app --host 0.0.0.0 --port $PORT`.

### Deploying the Frontend (Vercel)
1. Push your repository to GitHub.
2. Import the project in Vercel.
3. Set the Root Directory to `apps/frontend`.
4. In the Vercel Environment Variables, add `NEXT_PUBLIC_API_URL` pointing to your deployed FastAPI backend URL (e.g., `https://repolens-backend.up.railway.app`).
5. Click **Deploy**.

---

## 🧠 Architecture Overview

RepoLens utilizes a two-tier architecture:
- The **FastAPI Backend** acts as a local agent, scanning the filesystem securely and constructing the Abstract Syntax Tree (AST)/Regex dependency graphs. It calculates complexity scores and manages SQLite-based AI caching to reduce API costs.
- The **Next.js Frontend** is a stateless visualization layer that consumes the graph data, running a local D3 simulation for optimal node placement before handing off rendering to React Flow.

---

## 📄 License
MIT License
