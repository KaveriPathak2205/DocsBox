# DocsBox — Next.js companion web app

The Vercel-deployable Next.js 15 web app lives in `/web/`.

## Local development

```bash
cd web
npm install
cp .env.example .env.local
# Set NEXT_PUBLIC_BACKEND_URL to your FastAPI server (e.g. http://localhost:8000)
npm run dev
```

Open http://localhost:3000

## Deploy to Vercel

1. Import this GitHub repo on Vercel
2. **Set Root Directory to `web`** (critical — deploying the repo root causes 404)
3. Add env var: `NEXT_PUBLIC_BACKEND_URL` = your deployed FastAPI URL
4. Deploy

See `web/README.md` for full details.

The mobile app at `/frontend/` and the FastAPI backend at `/backend/` are separate deployment targets.
