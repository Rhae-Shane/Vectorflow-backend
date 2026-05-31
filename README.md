# VectorFlow — Pipeline API (Backend)

FastAPI service for the VectorFlow pipeline builder. Accepts a React Flow graph (nodes and edges), returns node/edge counts, and validates whether the graph is a **directed acyclic graph (DAG)**.

Used by the frontend **Submit** action (assessment Part 4). See the [frontend README](../frontend/README.md) for the full stack quick-start.

## Quick start

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API runs at [http://127.0.0.1:8000](http://127.0.0.1:8000).

Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Windows (PowerShell)

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

If activation is blocked, run once:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### With the frontend

```bash
# Terminal 1 — backend
cd backend && uvicorn main:app --reload

# Terminal 2 — frontend
cd frontend && npm install && npm start
```

Open [http://localhost:3000](http://localhost:3000). The frontend expects the API at [http://127.0.0.1:8000](http://127.0.0.1:8000) by default.

---

## Requirements

- Python 3.10+
- Dependencies in `requirements.txt`:
  - FastAPI
  - Uvicorn (with standard extras)
  - Pydantic v2

### Virtual environment (recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

---

## Run commands

| Command | Description |
|---------|-------------|
| `uvicorn main:app --reload` | Dev server with auto-reload (default port 8000) |
| `uvicorn main:app --reload --port 8001` | Dev server on a custom port |
| `python -m uvicorn main:app --reload` | Same as above if `uvicorn` is not on PATH |
| `fastapi dev main.py` | Alternative dev server (FastAPI CLI) |

---

## API reference

### `GET /`

Health check.

**Response**

```json
{ "Ping": "Pong" }
```

### `POST /pipelines/parse`

Parse a pipeline graph and validate DAG structure.

**Request body**

```json
{
  "nodes": [{ "id": "1", "type": "input", "data": {}, "position": { "x": 0, "y": 0 } }],
  "edges": [{ "id": "e1", "source": "1", "target": "2" }]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `nodes` | `array` | React Flow node objects (only length is used for counting) |
| `edges` | `array` | React Flow edge objects with `source` and `target` IDs |

**Response**

```json
{
  "num_nodes": 3,
  "num_edges": 2,
  "is_dag": true
}
```

| Field | Type | Description |
|-------|------|-------------|
| `num_nodes` | `integer` | Number of nodes in the request |
| `num_edges` | `integer` | Number of edges in the request |
| `is_dag` | `boolean` | `true` if edges form a DAG (no directed cycles) |

**Example (curl)**

```bash
curl -X POST http://127.0.0.1:8000/pipelines/parse \
  -H "Content-Type: application/json" \
  -d '{"nodes":[{"id":"a"},{"id":"b"}],"edges":[{"source":"a","target":"b"}]}'
```

---

## DAG validation

Cycle detection uses **Kahn's algorithm** (topological sort via in-degree counting):

1. Build an adjacency list and in-degree map from each edge's `source` → `target`.
2. Start with all nodes that have in-degree `0`.
3. Repeatedly remove those nodes and decrement neighbors' in-degrees.
4. If every node in the graph was visited, the graph is acyclic; otherwise a cycle exists.

Edge cases:

- Empty edge list → `is_dag: true`
- Edges missing `source` or `target` are skipped
- Self-loops and multi-node cycles → `is_dag: false`

---

## CORS

The API allows requests from the local frontend dev server:

- `http://localhost:3000`
- `http://127.0.0.1:3000`

To allow another origin, add it to `allow_origins` in `main.py`.

---

## Project layout

```
backend/
├── main.py              # FastAPI app, models, and DAG logic
├── requirements.txt     # Python dependencies
├── README.md
└── venv/                # Local virtual environment (optional, gitignored)
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `uvicorn` not found | Activate the venv or run `python -m uvicorn main:app --reload` |
| Port 8000 in use | `uvicorn main:app --reload --port 8001` and set `REACT_APP_API_URL` on the frontend |
| Frontend Submit fails / network error | Ensure this server is running on port 8000 |
| CORS errors | Confirm the frontend URL matches an entry in `allow_origins` |

---

## Related

- [Frontend README](../frontend/README.md) — pipeline editor UI, architecture, and assessment notes
- [OpenAPI docs](http://127.0.0.1:8000/docs) — available when the server is running
