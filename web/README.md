# DocsBox Web (Next.js)

The Vercel-deployable web frontend for DocsBox. Connects to the FastAPI backend in `../backend/`.

## Local development

```bash
cd web
npm install
cp .env.example .env.local
# Edit .env.local — set NEXT_PUBLIC_BACKEND_URL to your running FastAPI server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Deploy to Vercel

1. Push this repo to GitHub.
2. Import the project on [vercel.com](https://vercel.com).
3. **Set Root Directory to `web`** — this is the most common cause of 404 errors.
4. Add environment variable:
   - `NEXT_PUBLIC_BACKEND_URL` = your deployed FastAPI URL (e.g. `https://your-api.railway.app`)
5. Deploy.

Vercel auto-detects Next.js. No custom build command needed when root directory is `web`.

## Backend deployment

The FastAPI backend (`../backend/`) must be deployed separately (Railway, Render, Fly.io, etc.) with:

- `MONGO_URL`
- `DB_NAME`
- `JWT_SECRET`
- `EMERGENT_LLM_KEY` (optional, for AI chat)

Ensure CORS allows your Vercel domain (the backend already allows `*`).

## Why you were seeing 404

The repo root contains an Expo mobile app and a Python backend — **not** a Next.js app. Deploying the repo root to Vercel has nothing for Vercel to serve, which results in 404. Always set **Root Directory = `web`**.
