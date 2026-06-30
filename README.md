# 🔍 RepoLens

![RepoLens Preview](https://via.placeholder.com/1200x600/0F172A/3B82F6?text=RepoLens:+Visual+Architecture+Graph)

**RepoLens** is a powerful Repository Structure Analysis and Visualisation System. It automatically scans local codebases or GitHub repositories, extracts dependency relationships, calculates code metrics, visualizes architecture via interactive graphs, and provides AI-powered explanations using OpenAI or Google's Gemini models.

Built to solve the problem of navigating unfamiliar codebases, understanding large monorepos, and managing tech debt.

---

## 🎯 Deliverables Achieved

This project successfully implements all requested deliverables:

1. **The Backend (Python + FastAPI)**
   - Includes an engine script (`services/scanner.py` & `dependency_extractor.py`) that traverses a local directory or clones a GitHub URL.
   - Parses files to detect dependencies, imports, and calculate lines of code (LOC) and cyclomatic complexity.
   - Exposes REST API endpoints (`/analyze` and `/metrics`) that sends this map (nodes and connecting edges) to the frontend as JSON data.

2. **The Frontend (React + React Flow)**
   - A fully featured Next.js React project using the `@xyflow/react` library.
   - Fetches the JSON map from the Python backend via Axios.
   - Renders the codebase architecture on an infinite, draggable canvas where users can explore, click, and move files around. Includes a D3 force-directed layout for optimal node placement.

3. **The AI Integration (API Middleware)**
   - Clicking a node triggers a backend request to the `/explain-file` AI endpoint.
   - Passes the specific file's text to the AI (supporting both **Google Gemini** and **OpenAI**) with a custom code-review prompt.
   - Displays the resulting 5-bullet explanation in a sleek side panel (`FileDetailsPanel`) on the React frontend.
   - Includes a whole-repo Architectural Insight view using the `/explain-repository` endpoint.

---

## ✨ Features

- 🕸️ **Interactive Dependency Graph:** Force-directed node graph visualizing internal imports and circular dependencies.
- 📊 **Code Health Metrics:** Instant calculation of Cyclomatic Complexity, Lines of Code (LOC), Coupling, and overall Repo Health Score.
- 🤖 **AI-Powered Code Review:** Get file-level explanations and whole-repo architectural insights using **Gemini 1.5 Pro** or **OpenAI (GPT-4o)**.
- 🌐 **GitHub URL Support:** Paste any public GitHub URL to automatically clone and analyze it.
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
- **AI Integration:** `openai` SDK and `google-generativeai` SDK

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
   Copy `.env.example` to `.env` and add your API Key.
   ```bash
   cp .env.example .env
   ```
   *Note: You can provide EITHER an OpenAI API Key (starting with `sk-`) OR a Gemini API Key. The backend will automatically detect the provider.*
   ```env
   GEMINI_API_KEY=your_api_key_here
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

## 📄 License
MIT License
