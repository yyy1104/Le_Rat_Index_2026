# Le Rat Index 2026

Le Rat Index is a Paris rat-encounter simulator built for the 2026 municipal election context. It lets visitors estimate how many rats they might encounter per year based on arrondissement, lifestyle profile, and mayoral candidate.

The core simulation runs from versioned seed JSON in this repo. Neo4j powers graph exploration and richer explanation features, but it is optional for local development and not required for the main simulation flow.

Live demo: [www.parisrat.com](https://www.parisrat.com)

## Demo

<p align="center">
  <img src="docs/readme/video/demo.gif" alt="Le Rat Index demo" width="320" />
</p>

## Screenshots

| Simulation Result | Graph View |
| --- | --- |
| <img src="docs/readme/images/simulation_result.png" alt="Simulation result" width="320" /> | <img src="docs/readme/images/graph.jpg" alt="Graph view" width="320" /> |

## Run Locally

Local setup is the recommended way to explore or contribute to this project.

### Prerequisites

- Node.js 18+
- Python 3.12+
- Neo4j 5.x only if you want the optional graph features

### 1. Start the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

If you want to run without Neo4j, edit `backend/.env` and set:

```dotenv
NEO4J_URI=
NEO4J_USER=neo4j
NEO4J_PASSWORD=
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

Then start the API:

```bash
uvicorn app.main:app --reload
```

The backend will be available at `http://localhost:8000`.

### 2. Start the frontend

```bash
cd frontend
npm install
```

Create `frontend/.env` with:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_URL=http://localhost:5173
```

Then run:

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`.

### 3. Verify the app

- Open `http://localhost:5173`
- Check the backend health endpoint at `http://localhost:8000/api/health`
- Run through the arrondissement → lifestyle → candidate flow

Expected health response without Neo4j:

```json
{"status":"ok","neo4j_available":false}
```

Expected health response with Neo4j connected:

```json
{"status":"ok","neo4j_available":true}
```

## Optional Neo4j Setup

Neo4j is useful if you want the graph page and richer explanation data. You can host it locally or on Neo4j Aura.

### Option A: local Neo4j

Use Neo4j Desktop or Docker, then set `backend/.env`:

```dotenv
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

### Option B: Neo4j Aura

Set `backend/.env` with your Aura connection details:

```dotenv
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

### Load the graph data

From the project root:

```bash
python scripts/sync_to_neo4j.py
```

This imports the versioned seed data from `data/processed/` into Neo4j.

## Feature Availability

| Feature | Without Neo4j | With Neo4j |
| --- | --- | --- |
| Core simulation | Yes | Yes |
| Candidate/lifestyle/arrondissement flow | Yes | Yes |
| Explanation endpoints | Fallback/local JSON | Full graph-backed |
| Graph page | Limited or empty | Full |

## Optional Deployment

If you want to host the project instead of running it locally:

- backend: Railway
- frontend: Cloudflare Pages

For day-to-day open-source use, local setup should stay the primary path in this repo.

## Environment Variables

### Backend

`backend/.env`

| Variable | Required | Notes |
| --- | --- | --- |
| `NEO4J_URI` | No | Leave blank to disable Neo4j connection attempts |
| `NEO4J_USER` | No | Default is `neo4j` |
| `NEO4J_PASSWORD` | No | Needed only when Neo4j is enabled |
| `BACKEND_CORS_ORIGINS` | No | JSON array of allowed frontend origins |

### Frontend

`frontend/.env`

| Variable | Required | Notes |
| --- | --- | --- |
| `VITE_API_BASE_URL` | Yes for local dev | Use `http://localhost:8000` |
| `VITE_APP_URL` | No | Used for share links |

## Open Source Notes

- The canonical source data lives in `data/processed/`
- Neo4j should be treated as a rebuildable graph layer, not the primary source of truth
- For open source, prefer publishing the seed data and sync pipeline rather than committing a Neo4j `.dump` file into the repo

## License

MIT — see [LICENSE](./LICENSE) for details.
