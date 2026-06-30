# 🔍 RepoLens

![RepoLens Preview](https://via.placeholder.com/1200x600/0F172A/3B82F6?text=RepoLens:+Visual+Architecture+Graph)

**RepoLens** is a full-stack web application designed to automatically analyze, visualize, and explain software repositories. It parses local directories or remote GitHub URLs to extract abstract syntax trees, map file dependencies, calculate cyclomatic complexity, and present the repository as an interactive, draggable force-directed graph. 

It is built specifically to help developers quickly understand unfamiliar codebases, locate architectural hotspots, and mitigate technical debt.

---

## ✨ Description & Features

While there are existing static analysis tools, RepoLens differentiates itself by combining deep static AST analysis with a modern React Flow visualization and **context-aware AI integrations**.

### Core Deliverables Implemented
1. **The Backend (Python + FastAPI)**
   - **Local & Remote Traversal:** Capable of scanning a local file directory or automatically cloning and scanning a public GitHub URL.
   - **Dependency & Metric Parsing:** Analyzes files (Python, JS/TS, C/C++) to detect internal imports, outgoing edges, Lines of Code (LOC), cyclomatic complexity, and circular dependencies.
   - **REST API:** Exposes endpoints (`/analyze`, `/metrics`) that serve this deeply parsed map (nodes and edges) as a JSON payload to the frontend.

2. **The Frontend (Next.js + React Flow)**
   - **Infinite Canvas:** Uses `@xyflow/react` to render the JSON map on an infinite, draggable, and scrollable canvas.
   - **Physics Layout:** Implements D3 force-directed physics to automatically arrange nodes (files) and edges (imports) in an optimal, non-overlapping structure.
   - **Interactive Exploration:** Users can drag nodes, zoom in/out with the scroll wheel or trackpad, and explore complex architectures visually.

3. **The AI Integration (REST API Middleware)**
   - **File-Level Code Review:** Clicking any node in the graph opens a side panel and triggers a backend request to `/explain-file`. The backend securely passes the file's text to an AI provider.
   - **AI Explanations:** The AI responds with a 5-bullet summary detailing the file's responsibility, key functions, dependencies, architectural fit, and a concrete improvement suggestion.
   - **Repo-Level Insights:** An `/explain-repository` endpoint generates overarching architectural summaries and identifies systemic risks across the entire codebase.

---

## 🛠️ Tech Stack & Instructions to Compile/Run

### System Requirements
- Python 3.10+
- Node.js 18+
- Git

### 1. Backend Engine (FastAPI)

1. Open a terminal and navigate to the backend directory:
   ```bash
   cd apps/analysis-engine
   ```
2. Create and activate a Python virtual environment:
   ```bash
   # On macOS/Linux:
   python -m venv venv
   source venv/bin/activate
   
   # On Windows:
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   Create a `.env` file in the `apps/analysis-engine` folder and add your AI API key.
   ```env
   # You can use either Gemini OR OpenAI
   GEMINI_API_KEY=your_gemini_api_key_here
   # OR
   # GEMINI_API_KEY=sk-your_openai_api_key_here
   ```
5. Run the API server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
   *The backend will be live at `http://localhost:8000`*

### 2. Frontend Application (Next.js)

1. Open a **new** terminal window and navigate to the frontend directory:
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
4. Access the application:
   Open your browser and go to **`http://localhost:3000`**

---

## 🚀 Assumptions & Additional Features for Verification

To maximize utility and demonstrate technical depth, several assumptions were made and advanced features were integrated beyond the core requirements:

### 1. Advanced Architecture
- **Dual AI Provider Support:** Assuming testers might have access to different AI platforms, the AI integration automatically routes requests to **OpenAI (GPT-4o)** or **Google Gemini** depending on whether the API key provided begins with `sk-`. It bypasses deprecated Google SDKs and uses raw HTTPX REST calls for maximum reliability.
- **SQLite AI Caching Layer:** Assuming LLM calls can be expensive and slow, the backend hashes the file contents (SHA-256) and caches the AI responses in a local SQLite database (`repolens.db`). If a file hasn't changed, the AI explanation loads instantly.

### 2. Complex Graph Processing
- **D3 Force Physics:** Instead of relying on raw React Flow placement (which defaults to a straight line), the frontend runs a `d3-force` simulation to naturally cluster related files and push apart disconnected modules.
- **Complexity Heatmaps:** Nodes are color-coded (Green/Low, Yellow/Medium, Red/High) based on their cyclomatic complexity and scaled based on Lines of Code, allowing users to visually spot technical debt immediately.

### 3. UX & Aesthetics
- **Premium Glassmorphism UI:** Built with Tailwind CSS, the interface uses modern translucent panels (`backdrop-blur`) and fluid animations to feel like a premium developer tool rather than a standard internal dashboard.
- **Scroll-to-Pan:** The React Flow canvas was explicitly configured with `panOnScroll`, `panOnDrag`, and `zoomOnPinch` to ensure the infinite canvas feels exactly like modern design tools (Figma, Miro).

### 4. Code Base Scalability
- **Monorepo Ready:** The project itself is structured as a monorepo under the `apps/` directory to separate frontend and backend cleanly, representing best practices for full-stack deployments.

---

## 📄 License
MIT License
