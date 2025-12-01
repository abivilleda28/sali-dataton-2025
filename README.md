# SALI - Sistema de Análisis de Alertas

Dashboard de análisis de declaraciones patrimoniales con detección de anomalías.

## 🚀 Configuración de GitHub Pages

### 1. Activar GitHub Pages
1. Ve a: https://github.com/Antoniowtd/Dataton-2025---Tortilla-con-sal/settings/pages
2. En "Build and deployment":
   - **Source**: Selecciona "GitHub Actions" (NO "Deploy from a branch")
3. Guarda los cambios

### 2. Configurar Secrets
1. Ve a: https://github.com/Antoniowtd/Dataton-2025---Tortilla-con-sal/settings/secrets/actions
2. Click en "New repository secret"
3. Agrega estos secrets:

**SECRET 1:**
- Name: `NEXT_PUBLIC_API_BASE`
- Value: La URL de tu backend (ej: `https://tu-backend.onrender.com` o `http://localhost:8000` para pruebas)

**SECRET 2:**
- Name: `BASE_PATH`
- Value: `/Dataton-2025---Tortilla-con-sal`

### 3. Activar el Workflow
1. Ve a: https://github.com/Antoniowtd/Dataton-2025---Tortilla-con-sal/actions
2. Si ves el workflow "Deploy to GitHub Pages", haz click en él
3. Click en "Run workflow" → "Run workflow"
4. Espera 2-3 minutos a que termine

### 4. Verificar el despliegue
Tu sitio estará en: https://antoniowtd.github.io/Dataton-2025---Tortilla-con-sal/

## 🖥️ Desarrollo Local

### Frontend (Next.js)
```bash
npm install
npm run dev
```
Abre http://localhost:3000

### Backend (FastAPI)
```bash
cd backend
pip install fastapi uvicorn pandas sqlalchemy
python -m uvicorn main:app --reload
```
API en http://localhost:8000

## 📊 Estructura del Proyecto
```
├── app/              # Páginas de Next.js
├── components/       # Componentes React
├── backend/          # API FastAPI
│   └── main.py
├── public/           # Imágenes y archivos estáticos
└── .github/
    └── workflows/
        └── pages.yml # GitHub Actions
```

## ⚠️ Notas Importantes
- El backend debe desplegarse por separado (Render, Railway, Fly.io)
- Los archivos `.db` no se suben a GitHub (están en .gitignore)
- GitHub Pages solo sirve el frontend estático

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
