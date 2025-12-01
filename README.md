# Dataton-2025---Tortilla-con-sal

## Deploy Frontend to GitHub Pages

1. Set API base env for production:
	- On Pages build or locally before `next build`, set `NEXT_PUBLIC_API_BASE` to your deployed backend URL, e.g. `https://your-api.onrender.com`.
	- If publishing under a repo path, set `BASE_PATH="/Dataton-2025---Tortilla-con-sal"`.
2. Static export:
	```pwsh
	$env:NEXT_PUBLIC_API_BASE = "https://your-api.example.com"
	$env:BASE_PATH = "/Dataton-2025---Tortilla-con-sal"
	npm run build
	npm run export
	```
	Output will be in `out/`.
3. Publish `out/` to GitHub Pages.

## Deploy Backend (FastAPI)
GitHub Pages cannot run a backend. Deploy FastAPI on Render/Railway/Fly.io:
- Build a service, set `CORS` to allow your Pages domain.
- Note the public URL and set it as `NEXT_PUBLIC_API_BASE`.

## Development
- Frontend dev: `npm run dev`
- Backend dev:
  ```pwsh
  cd backend
  python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
  ```
Repositorio de proyecto

## Recharts Example
- **File**: `recharts-example.html` — a minimal example using CDN React + `recharts`.
- **How to run**: open `recharts-example.html` in your browser. It uses UMD builds from `unpkg` and Babel for in-browser JSX (for demo only).

Notes:
- This example is intentionally self-contained and requires no build step. For production use, prefer a bundler (Vite, Webpack) and install `react`, `react-dom`, and `recharts` from npm.
