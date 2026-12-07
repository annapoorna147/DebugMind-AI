# DebugMind AI

### AI-Powered Intelligent Python Debugging Assistant

DebugMind AI is an intelligent debugging platform that combines static code analysis, AST-based bug detection, AI-powered explanations, safe automated fixes, and code quality analytics in a modern web dashboard.

Built with **FastAPI, Python, React, and Google's Gemini API**.

---

## Features

### Intelligent Code Analysis
- Python syntax error detection.
- Static analysis using Ruff.
- Traceback and runtime error analysis.
- AST-based bug pattern detection.
- AI-powered debugging explanations using Gemini.

### Bug Detection
Currently detects patterns including:
- Mutable default arguments.
- Unsafe use of `eval()` and `exec()`.
- Division and modulo by zero with literal zero.
- Bare exception handlers.
- Empty exception handlers.
- Identity comparisons against literals.
- Exact equality comparisons involving float literals.

### Safe Automated Fixing
- Detects supported mutable default argument patterns.
- Generates corrected Python code.
- Keeps original submitted code unchanged.
- Does not execute submitted code.

### Intelligent Fix Recommendations
- Rule-based recommendations linked to detected findings.
- Suggested corrections and example code.
- Indicates whether a finding supports automated fixing.

### Code Quality Analytics
- Function-level cyclomatic complexity approximation.
- Maintainability score.
- Duplicate function-body detection.
- Estimated technical debt.

**Note:** Maintainability scores and technical debt are heuristic estimates, not standardized measurements. Duplicate detection focuses on identical function bodies.

### Interactive Dashboard
- Monaco code editor.
- Analyze with AI and Safe Fix actions.
- Findings and severity distribution.
- Detailed code quality analytics.
- Persistent analysis history using browser local storage.
- Responsive dark-themed interface.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Code Editor | Monaco Editor |
| Styling | CSS |
| Icons | Lucide React |
| API Communication | Axios |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| Static Analysis | Ruff, Python AST |
| AI | Google Gemini API |
| Testing | Pytest |
| Deployment | Render and Vercel (planned) |

---

## Project Architecture

```text
DebugMind-AI/
│
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   │   └── debug.py
│   │   ├── prompts/
│   │   │   └── debugging_prompt.py
│   │   ├── services/
│   │   │   ├── ai/
│   │   │   ├── analyzer/
│   │   │   ├── debugger/
│   │   │   └── validator/
│   │   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   └── package.json
│
├── render.yaml
├── README.md
└── .gitignore
```

---

## Getting Started

### Prerequisites

- Python 3.13+
- Node.js and npm
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/annapoorna147/DebugMind-AI.git
cd DebugMind-AI
```

### 2. Configure the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Start the backend:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Backend:
- http://127.0.0.1:8001
- API health: http://127.0.0.1:8001/api/health
- Interactive API documentation: http://127.0.0.1:8001/docs

### 3. Configure the frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

The frontend API client defaults to `http://127.0.0.1:8001`.

For a different backend URL, configure `VITE_API_URL` in the frontend environment.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome response |
| GET | `/api/health` | Backend health check |
| POST | `/api/debug` | Analyze Python code |
| POST | `/api/fix` | Apply supported safe fixes |

### Debug request example

```json
{
  "code": "def add_item(item, items=[]):\n    items.append(item)\n    return items",
  "traceback": null
}
```

### Fix request example

```json
{
  "code": "def add_item(item, items=[]):\n    items.append(item)\n    return items"
}
```

Explore the complete request and response schemas at `/docs` while the backend is running.

---

## Running Tests

Activate the backend virtual environment and run:

```bash
cd backend
source .venv/bin/activate
pytest -q
```

Expected result for the current test suite:

**55 passed**

Run frontend checks:

```bash
cd frontend
npm run lint
npm run build
```

---

## Security and Limitations

- Keep API keys in environment variables.
- Never commit `.env` files or credentials.
- API request validation limits submitted code to 50,000 characters and traceback input to 20,000 characters.
- CORS is configurable using `CORS_ORIGINS`.
- Safe fixing is limited to explicitly supported patterns; it does not automatically repair every detected issue.
- Submitted code is analyzed, not executed by the safe fixer.
- AI analysis requires a valid Gemini API key.
- Analysis history is stored in the user's browser local storage.

---

## Deployment

The repository includes a `render.yaml` Blueprint configuration for the FastAPI backend.

Backend deployment:
- Platform: Render
- Root directory: `backend`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

Required backend environment variables:
- `GEMINI_API_KEY`
- `GEMINI_MODEL`
- `CORS_ORIGINS`

Frontend deployment is planned using Vercel. Configure `VITE_API_URL` with the deployed backend URL and add the deployed frontend origin to the backend's `CORS_ORIGINS`.

**Public deployment URLs will be added after deployment is completed.**

---

## Future Improvements

- Support for additional programming languages.
- More advanced automated fixes.
- Expanded debugging and testing workflows.
- User authentication and cloud-based analysis history.
- More detailed code quality insights.

---

## Author

**Annapoorna**

Electronics and Communication Engineering Student  
GitHub: [@annapoorna147](https://github.com/annapoorna147)

---

## License

This project is currently available as a personal portfolio project. A formal open-source license can be added separately.
